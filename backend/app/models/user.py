from datetime import datetime
from sqlalchemy import BigInteger, Integer
from app import db

_id_type = BigInteger().with_variant(Integer, 'sqlite')

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(_id_type, primary_key=True, autoincrement=True)
    token = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    keywords = db.relationship('Keyword', backref='user', lazy=True, cascade='all, delete-orphan')
    histories = db.relationship('NotificationHistory', backref='user', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'userId': self.id,
            'token': self.token,
            'createdAt': self.created_at.isoformat()
        }
