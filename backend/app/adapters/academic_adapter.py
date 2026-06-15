from typing import List
from app.adapters.base_adapter import NoticeAdapter, RawNoticeDto

class AcademicAdapter(NoticeAdapter):
    """학사 공지사항 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "ACADEMIC"
        self.url = "https://www.syu.ac.kr/academic/academic-notice/"

    def fetch_latest_notices(self) -> List[RawNoticeDto]:
        soup = self._fetch_page()
        if not soup:
            return []

        notices = self._parse_table_rows(soup)
        return [
            RawNoticeDto(
                board_code=self.board_code,
                native_id=notice['native_id'],
                title=notice['title'],
                content=notice['content'],
                url=notice['url']
            )
            for notice in notices
        ]
