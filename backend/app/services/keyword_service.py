from app import db
from app.models import Keyword, User

class KeywordService:
    @staticmethod
    def add_keyword(user_id: int, keyword_text: str) -> dict:
        """FR-03: 키워드 등록"""
        try:
            existing = Keyword.query.filter_by(
                user_id=user_id,
                keyword_text=keyword_text
            ).first()

            if existing:
                return {'success': False, 'error': 'Duplicate keyword'}

            keyword = Keyword(user_id=user_id, keyword_text=keyword_text)
            db.session.add(keyword)
            db.session.commit()
            return {'success': True, 'keyword': keyword.to_dict()}
        except Exception as e:
            db.session.rollback()
            return {'success': False, 'error': str(e)}

    @staticmethod
    def get_user_keywords(user_id: int) -> list:
        """FR-08: 등록된 키워드 목록 조회"""
        try:
            keywords = Keyword.query.filter_by(user_id=user_id).all()
            return [kw.to_dict() for kw in keywords]
        except Exception as e:
            print(f"Get keywords error: {e}")
            return []

    @staticmethod
    def update_keyword(keyword_id: int, new_text: str) -> dict:
        """FR-04: 키워드 수정"""
        try:
            keyword = Keyword.query.get(keyword_id)
            if not keyword:
                return {'success': False, 'error': 'Keyword not found'}

            keyword.keyword_text = new_text
            db.session.commit()
            return {'success': True, 'keyword': keyword.to_dict()}
        except Exception as e:
            db.session.rollback()
            return {'success': False, 'error': str(e)}

    @staticmethod
    def delete_keyword(keyword_id: int) -> dict:
        """FR-05: 키워드 삭제"""
        try:
            keyword = Keyword.query.get(keyword_id)
            if not keyword:
                return {'success': False, 'error': 'Keyword not found'}

            db.session.delete(keyword)
            db.session.commit()
            return {'success': True}
        except Exception as e:
            db.session.rollback()
            return {'success': False, 'error': str(e)}
