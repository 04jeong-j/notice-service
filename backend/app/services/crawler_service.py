from typing import List
from app import db
from app.models import RawNotice, User, Keyword
from app.adapters import NoticeAdapterFactory
from app.adapters.base_adapter import RawNoticeDto
from app.services.matching_engine import KeywordMatchingEngine
from app.services.notification_service import NotificationService


class CrawlerService:
    @staticmethod
    def crawl_and_notify():
        """
        정기 배치: 모든 게시판 크롤링 → 어댑터 변환 → 키워드 매칭 → 알림 발송
        """
        try:
            adapters = NoticeAdapterFactory.get_all_adapters()
            all_dtos = []

            for adapter in adapters:
                try:
                    all_dtos.extend(adapter.fetch_latest_notices())
                except Exception as e:
                    print(f"Adapter error for {adapter.__class__.__name__}: {e}")
                    continue

            CrawlerService.ingest_notices(all_dtos)

        except Exception as e:
            print(f"Crawler service error: {e}")

    @staticmethod
    def ingest_notices(dtos: List[RawNoticeDto]) -> dict:
        """
        공지 DTO 목록을 DB에 저장하고 신규 공지만 매칭·알림 처리.
        크롤러와 테스트 주입 API가 공통 사용.
        """
        new_notices = []

        try:
            for dto in dtos:
                existing = RawNotice.query.filter_by(
                    board_code=dto.board_code,
                    native_id=dto.native_id
                ).first()

                if existing:
                    continue

                notice = RawNotice(
                    board_code=dto.board_code,
                    native_id=dto.native_id,
                    title=dto.title,
                    content=dto.content,
                    url=dto.url
                )
                db.session.add(notice)
                new_notices.append(notice)

            db.session.commit()

            matched_count = 0
            if new_notices:
                matched_count = CrawlerService._process_matches(new_notices)

            return {
                'inserted': len(new_notices),
                'matched_count': matched_count,
                'notices': new_notices
            }

        except Exception as e:
            print(f"Ingest notices error: {e}")
            db.session.rollback()
            return {'inserted': 0, 'matched_count': 0, 'notices': []}

    @staticmethod
    def _process_matches(notices: List[RawNotice]) -> int:
        """매칭 및 알림 발송 처리. 매칭 건수 반환."""
        match_result = KeywordMatchingEngine.match_and_trigger(notices)
        sent = 0

        for notification in match_result['notifications']:
            user = User.query.get(notification['user_id'])
            notice = RawNotice.query.get(notification['notice_id'])

            if user and notice:
                keyword = Keyword.query.get(notification['keyword_id'])
                keyword_text = keyword.keyword_text if keyword else "알림"

                if NotificationService.send_notification(
                    user.id,
                    user.token,
                    notice,
                    notification['keyword_id'],
                    keyword_text
                ):
                    sent += 1

        return match_result['matched']
