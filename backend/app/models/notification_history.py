from datetime import datetime
from sqlalchemy import BigInteger, Integer
from app import db

_id_type = BigInteger().with_variant(Integer, 'sqlite')

class NotificationHistory(db.Model):
    __tablename__ = 'notification_histories'
    id = db.Column(_id_type, primary_key=True, autoincrement=True)
    user_id = db.Column(_id_type, db.ForeignKey('users.id'), nullable=False)
    keyword_id = db.Column(_id_type, db.ForeignKey('keywords.id'), nullable=True)
    raw_notice_id = db.Column(_id_type, db.ForeignKey('raw_notices.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='PENDING')
    sent_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    keyword = db.relationship('Keyword')
    notice = db.relationship('RawNotice')

    __table_args__ = (
        db.Index('idx_histories_user_time', 'user_id', 'sent_at'),
        db.Index('idx_histories_status_time', 'status', 'sent_at'),
    )

    def to_dict(self):
        return {
            'historyId': self.id,
            'userId': self.user_id,
            'keywordId': self.keyword_id,
            'noticeId': self.raw_notice_id,
            'status': self.status,
            'sentAt': self.sent_at.isoformat()
        }
