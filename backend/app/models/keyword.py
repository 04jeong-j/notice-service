from datetime import datetime
from sqlalchemy import BigInteger, Integer
from app import db

_id_type = BigInteger().with_variant(Integer, 'sqlite')

class Keyword(db.Model):
    __tablename__ = 'keywords'
    id = db.Column(_id_type, primary_key=True, autoincrement=True)
    user_id = db.Column(_id_type, db.ForeignKey('users.id'), nullable=False)
    keyword_text = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'keyword_text', name='uk_user_keyword'),
        db.Index('idx_keywords_text', 'keyword_text'),
    )

    def to_dict(self):
        return {
            'keywordId': self.id,
            'keywordText': self.keyword_text,
            'createdAt': self.created_at.isoformat()
        }
