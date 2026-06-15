from typing import List
from app.adapters.base_adapter import NoticeAdapter, RawNoticeDto

class EventAdapter(NoticeAdapter):
    """행사 공지 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "EVENT"
        self.url = "https://www.syu.ac.kr/university-square/notice/event/"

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

class CampusNoticeAdapter(NoticeAdapter):
    """생활 공지 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "CAMPUS"
        self.url = "https://www.syu.ac.kr/university-square/notice/campus-notice/"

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

class EmploymentAdapter(NoticeAdapter):
    """취업/창업 공지 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "EMPLOYMENT"
        self.url = "https://www.syu.ac.kr/university-square/notice/employment-founding-announcement/"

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

class ExternalNoticeAdapter(NoticeAdapter):
    """외부 공지 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "EXTERNAL"
        self.url = "https://www.syu.ac.kr/university-square/notice/external-notice/"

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

class JobOfferAdapter(NoticeAdapter):
    """추천 채용 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "JOBOFFER"
        self.url = "https://www.syu.ac.kr/university-square/notice/job-offer/"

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

class RecruitmentAdapter(NoticeAdapter):
    """채용 공고 어댑터"""
    def __init__(self):
        super().__init__()
        self.board_code = "RECRUITMENT"
        self.url = "https://www.syu.ac.kr/university-square/notice/recruitment/"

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
