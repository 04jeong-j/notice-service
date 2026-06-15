from app import db
from app.models import NotificationHistory, RawNotice, User, Keyword
from app.services.notification_strategies import (
    DiscordNotificationStrategy,
    TelegramNotificationStrategy,
    NotificationStrategy,
)


class NotificationService:
    MAX_RETRIES = 3

    @staticmethod
    def _select_strategy(user_token: str) -> NotificationStrategy:
        if user_token.startswith('http'):
            return DiscordNotificationStrategy()
        return TelegramNotificationStrategy()

    @staticmethod
    def already_notified(user_id: int, keyword_id: int, notice_id: int) -> bool:
        """FR-09: 동일 유저·키워드·공지 조합의 성공 알림 여부 확인"""
        return NotificationHistory.query.filter_by(
            user_id=user_id,
            keyword_id=keyword_id,
            raw_notice_id=notice_id,
            status='SUCCESS'
        ).first() is not None

    @staticmethod
    def send_notification(user_id: int, user_token: str, notice: RawNotice,
                          keyword_id: int, keyword_text: str) -> bool:
        """Strategy 패턴 기반 알림 전송 + FR-10 재시도"""
        if NotificationService.already_notified(user_id, keyword_id, notice.id):
            return True

        strategy = NotificationService._select_strategy(user_token)

        for attempt in range(1, NotificationService.MAX_RETRIES + 1):
            success = strategy.send(
                user_token, notice.title, keyword_text, notice.url
            )
            if success:
                NotificationService.log_notification_history(
                    user_id, keyword_id, notice.id, 'SUCCESS'
                )
                return True

            if attempt < NotificationService.MAX_RETRIES:
                NotificationService.log_notification_history(
                    user_id, keyword_id, notice.id, 'RETRYING'
                )
                print(f"Notification retry {attempt}/{NotificationService.MAX_RETRIES}")

        NotificationService.log_notification_history(
            user_id, keyword_id, notice.id, 'FAIL'
        )
        return False

    @staticmethod
    def retry_failed_notifications() -> int:
        """FR-10: FAIL 상태 알림 재시도 (배치)"""
        failed_histories = NotificationHistory.query.filter_by(
            status='FAIL'
        ).order_by(NotificationHistory.sent_at.asc()).limit(50).all()

        retried = 0
        for history in failed_histories:
            user = User.query.get(history.user_id)
            notice = RawNotice.query.get(history.raw_notice_id)
            keyword = Keyword.query.get(history.keyword_id) if history.keyword_id else None

            if not user or not notice:
                continue

            if NotificationService.already_notified(
                history.user_id, history.keyword_id, history.raw_notice_id
            ):
                history.status = 'SUCCESS'
                retried += 1
                continue

            strategy = NotificationService._select_strategy(user.token)
            keyword_text = keyword.keyword_text if keyword else "알림"
            success = strategy.send(
                user.token, notice.title, keyword_text, notice.url
            )

            if success:
                history.status = 'SUCCESS'
                retried += 1
            else:
                history.status = 'FAIL'

        try:
            db.session.commit()
        except Exception as e:
            print(f"Retry batch commit error: {e}")
            db.session.rollback()

        return retried

    @staticmethod
    def log_notification_history(user_id: int, keyword_id: int, notice_id: int, status: str):
        """알림 발송 이력 기록"""
        try:
            history = NotificationHistory(
                user_id=user_id,
                keyword_id=keyword_id,
                raw_notice_id=notice_id,
                status=status
            )
            db.session.add(history)
            db.session.commit()
        except Exception as e:
            print(f"History logging error: {e}")
            db.session.rollback()
