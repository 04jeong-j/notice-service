import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['SIMULATION_MODE'] = 'true'

from app.adapters.adapter_factory import NoticeAdapterFactory
from app.adapters.base_adapter import NoticeAdapter, RawNoticeDto
from typing import List


class TestNoticeAdapterFactory(unittest.TestCase):
    """4.1.2 어댑터 교체 검증 - Factory 패턴 단위 테스트"""

    def test_get_adapter_academic(self):
        adapter = NoticeAdapterFactory.get_adapter('ACADEMIC')
        self.assertEqual(adapter.board_code, 'ACADEMIC')

    def test_get_adapter_event(self):
        adapter = NoticeAdapterFactory.get_adapter('EVENT')
        self.assertEqual(adapter.board_code, 'EVENT')

    def test_unknown_board_raises(self):
        with self.assertRaises(ValueError):
            NoticeAdapterFactory.get_adapter('UNKNOWN')

    def test_register_new_adapter(self):
        class MockAdapter(NoticeAdapter):
            def __init__(self):
                super().__init__()
                self.board_code = 'MOCK'

            def fetch_latest_notices(self):
                return [RawNoticeDto(
                    board_code='MOCK', native_id='1',
                    title='Test', content='Test body', url='http://test'
                )]

        NoticeAdapterFactory.register_adapter('MOCK', MockAdapter)
        adapter = NoticeAdapterFactory.get_adapter('MOCK')
        notices = adapter.fetch_latest_notices()
        self.assertEqual(len(notices), 1)
        self.assertEqual(notices[0].board_code, 'MOCK')
        self.assertNotEqual(notices[0].content, notices[0].title)

    def test_adapter_swap_does_not_affect_other_boards(self):
        class SwapAcademicAdapter(NoticeAdapter):
            def __init__(self):
                super().__init__()
                self.board_code = 'ACADEMIC'

            def fetch_latest_notices(self):
                return [RawNoticeDto(
                    board_code='ACADEMIC', native_id='swapped',
                    title='Swapped', content='Swapped content', url='http://swapped'
                )]

        original_academic = NoticeAdapterFactory._adapters['ACADEMIC']
        NoticeAdapterFactory.register_adapter('ACADEMIC', SwapAcademicAdapter)

        try:
            academic_notices = NoticeAdapterFactory.get_adapter('ACADEMIC').fetch_latest_notices()
            event_adapter = NoticeAdapterFactory.get_adapter('EVENT')

            self.assertEqual(academic_notices[0].native_id, 'swapped')
            self.assertEqual(event_adapter.board_code, 'EVENT')
        finally:
            NoticeAdapterFactory.register_adapter('ACADEMIC', original_academic)


if __name__ == '__main__':
    unittest.main()
