from app.adapters.base_adapter import NoticeAdapter
from app.adapters.academic_adapter import AcademicAdapter
from app.adapters.scholarship_adapter import ScholarshipAdapter
from app.adapters.syu_adapters import (
    EventAdapter, CampusNoticeAdapter, EmploymentAdapter,
    ExternalNoticeAdapter, JobOfferAdapter, RecruitmentAdapter
)

class NoticeAdapterFactory:
    _adapters = {
        'ACADEMIC': AcademicAdapter,
        'SCHOLARSHIP': ScholarshipAdapter,
        'EVENT': EventAdapter,
        'CAMPUS': CampusNoticeAdapter,
        'EMPLOYMENT': EmploymentAdapter,
        'EXTERNAL': ExternalNoticeAdapter,
        'JOBOFFER': JobOfferAdapter,
        'RECRUITMENT': RecruitmentAdapter,
    }

    @classmethod
    def get_adapter(cls, board_code: str) -> NoticeAdapter:
        adapter_class = cls._adapters.get(board_code.upper())
        if adapter_class is None:
            raise ValueError(f"Unknown board code: {board_code}")
        return adapter_class()

    @classmethod
    def register_adapter(cls, board_code: str, adapter_class):
        cls._adapters[board_code.upper()] = adapter_class

    @classmethod
    def get_all_adapters(cls):
        return [adapter_class() for adapter_class in cls._adapters.values()]
