import os
import sys
import unittest
from unittest.mock import patch
import werkzeug

if not hasattr(werkzeug, '__version__'):
    werkzeug.__version__ = '3.0.0'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['SIMULATION_MODE'] = 'true'

from app import create_app, db
from app.models import User, Keyword, RawNotice, NotificationHistory
from app.services.crawler_service import CrawlerService
from app.adapters.adapter_factory import NoticeAdapterFactory
from app.adapters.base_adapter import NoticeAdapter, RawNoticeDto
from typing import List

app = create_app()


class TestE2EFlow(unittest.TestCase):
    """4.2.1 End-to-End: 키워드 등록 → 크롤링 → 매칭 → 알림"""

    def setUp(self):
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()

        user = User(token='https://discord.com/api/webhooks/test/e2e')
        db.session.add(user)
        db.session.commit()
        self.user_id = user.id

        keyword = Keyword(user_id=self.user_id, keyword_text='장학금')
        db.session.add(keyword)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    @patch('app.services.notification_strategies.requests.post')
    def test_keyword_to_notification_flow(self, mock_post):
        from unittest.mock import MagicMock
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_post.return_value = mock_response

        CrawlerService.crawl_and_notify()

        notice = RawNotice.query.filter_by(board_code='ACADEMIC').first()
        if not notice:
            notice = RawNotice.query.first()
        self.assertIsNotNone(notice, '크롤링된 공지가 있어야 합니다')
        self.assertIn('장학금', notice.content)

        history = NotificationHistory.query.filter_by(
            user_id=self.user_id, status='SUCCESS'
        ).first()
        self.assertIsNotNone(history, '알림 이력이 생성되어야 합니다')

    def test_openapi_user_registration(self):
        client = app.test_client()
        response = client.post('/api/v1/users', json={
            'token': 'https://discord.com/api/webhooks/new/test'
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('userId', data)
        self.assertIn('createdAt', data)

    def test_openapi_keyword_crud(self):
        client = app.test_client()

        create_resp = client.post(
            f'/api/v1/users/{self.user_id}/keywords',
            json={'keywordText': '수강신청'}
        )
        self.assertEqual(create_resp.status_code, 201)

        list_resp = client.get(f'/api/v1/users/{self.user_id}/keywords')
        self.assertEqual(list_resp.status_code, 200)
        self.assertIsInstance(list_resp.get_json(), list)

        keyword_id = create_resp.get_json()['keywordId']
        delete_resp = client.delete(f'/api/v1/keywords/{keyword_id}')
        self.assertEqual(delete_resp.status_code, 204)

    def test_openapi_histories_array_response(self):
        client = app.test_client()
        response = client.get(f'/api/v1/users/{self.user_id}/histories')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.get_json(), list)


class TestAdapterSwap(unittest.TestCase):
    """4.1.2 게시판 구조 변경 시 어댑터만 교체하여 정상 작동 검증"""

    def test_swapped_adapter_produces_valid_dto(self):
        class ReplacementAdapter(NoticeAdapter):
            def __init__(self):
                super().__init__()
                self.board_code = 'REPLACED'

            def fetch_latest_notices(self) -> List[RawNoticeDto]:
                return [RawNoticeDto(
                    board_code='REPLACED',
                    native_id='999',
                    title='교체된 어댑터 공지',
                    content='장학금 관련 교체 테스트 본문',
                    url='https://example.com/999'
                )]

        original_academic = NoticeAdapterFactory._adapters['ACADEMIC']
        NoticeAdapterFactory.register_adapter('ACADEMIC', ReplacementAdapter)

        try:
            swapped = NoticeAdapterFactory.get_adapter('ACADEMIC')
            notices = swapped.fetch_latest_notices()

            self.assertEqual(len(notices), 1)
            dto = notices[0]
            self.assertEqual(dto.board_code, 'REPLACED')
            self.assertTrue(dto.content)
            self.assertTrue(dto.url)
        finally:
            NoticeAdapterFactory.register_adapter('ACADEMIC', original_academic)

    def test_detail_content_extraction_in_simulation(self):
        adapter = NoticeAdapterFactory.get_adapter('ACADEMIC')
        content = adapter._fetch_detail_content(
            'https://example.com/detail', '테스트 제목'
        )
        self.assertIn('장학금', content)


if __name__ == '__main__':
    unittest.main()
