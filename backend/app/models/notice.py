from datetime import datetime
from sqlalchemy import BigInteger, Integer
from app import db

_id_type = BigInteger().with_variant(Integer, 'sqlite')

class RawNotice(db.Model):
    __tablename__ = 'raw_notices'
    id = db.Column(_id_type, primary_key=True, autoincrement=True)
    board_code = db.Column(db.String(50), nullable=False)
    native_id = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=True)
    url = db.Column(db.String(1024), nullable=False)
    scraped_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('board_code', 'native_id', name='uk_board_native'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'boardCode': self.board_code,
            'nativeId': self.native_id,
            'title': self.title,
            'url': self.url,
            'scrapedAt': self.scraped_at.isoformat()
        }
