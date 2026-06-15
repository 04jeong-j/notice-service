import os
import sys
import unittest
from unittest.mock import patch, MagicMock
import werkzeug

if not hasattr(werkzeug, '__version__'):
    werkzeug.__version__ = '3.0.0'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['SIMULATION_MODE'] = 'true'

from app import create_app, db
from app.models import User, Keyword, RawNotice, NotificationHistory


class TestDevNoticeInjection(unittest.TestCase):
    """개발용 테스트 공지 주입 → 매칭 → 알림(mock) 검증"""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()

    def setUp(self):
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()

        user = User(token='https://discord.com/api/webhooks/test/dev')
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
    def test_dev_api_injects_notice_and_sends_notification(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_post.return_value = mock_response

        response = self.client.post('/api/v1/dev/test-notices', json={
            'title': '[테스트] 장학금 신청 안내',
            'content': '2026학년도 1학기 장학금 신청 기간 안내입니다.',
            'boardCode': 'TEST'
        })

        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertIn('noticeId', data)
        self.assertEqual(data['boardCode'], 'TEST')
        self.assertGreaterEqual(data['matchedCount'], 1)
        self.assertTrue(data['notified'])

        notice = RawNotice.query.get(data['noticeId'])
        self.assertIsNotNone(notice)
        self.assertIn('장학금', notice.title)

        history = NotificationHistory.query.filter_by(
            user_id=self.user_id, status='SUCCESS'
        ).first()
        self.assertIsNotNone(history, '알림 이력이 생성되어야 합니다')
        mock_post.assert_called()

    def test_dev_api_requires_title(self):
        response = self.client.post('/api/v1/dev/test-notices', json={
            'title': '   ',
            'content': '본문'
        })
        self.assertEqual(response.status_code, 400)

    @patch('app.services.notification_strategies.requests.post')
    def test_dev_api_duplicate_native_id_returns_409(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_post.return_value = mock_response

        payload = {
            'title': '장학금 중복 테스트',
            'content': '장학금',
            'nativeId': 'test-dup-001'
        }
        first = self.client.post('/api/v1/dev/test-notices', json=payload)
        self.assertEqual(first.status_code, 201)

        second = self.client.post('/api/v1/dev/test-notices', json=payload)
        self.assertEqual(second.status_code, 409)


if __name__ == '__main__':
    unittest.main()
