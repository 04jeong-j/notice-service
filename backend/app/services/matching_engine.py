import re
from typing import List
from app import db
from app.models import Keyword, RawNotice, NotificationHistory

class KeywordMatchingEngine:
    @staticmethod
    def match_and_trigger(new_notices: List[RawNotice]) -> dict:
        """
        신규 공지사항을 사용자 키워드와 매칭하고 알림 발송 대상 추출
        FR-06: 키워드 매칭 구현
        """
        match_result = {
            'total': 0,
            'matched': 0,
            'failed': 0,
            'notifications': []
        }

        try:
            keywords = Keyword.query.all()
            keyword_pool = {kw.id: (kw.keyword_text, kw.user_id) for kw in keywords}

            for notice in new_notices:
                content = f"{notice.title} {notice.content}".lower()

                for keyword_id, (keyword_text, user_id) in keyword_pool.items():
                    try:
                        pattern = re.compile(keyword_text, re.IGNORECASE)
                        if pattern.search(content):
                            notification = {
                                'user_id': user_id,
                                'keyword_id': keyword_id,
                                'notice_id': notice.id,
                                'status': 'SUCCESS'
                            }
                            match_result['notifications'].append(notification)
                            match_result['matched'] += 1
                    except Exception as e:
                        print(f"Regex error for keyword {keyword_text}: {e}")
                        match_result['failed'] += 1

                match_result['total'] += 1

            return match_result

        except Exception as e:
            print(f"Matching engine error: {e}")
            return match_result
