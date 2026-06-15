import os
import sys
import unittest
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['SIMULATION_MODE'] = 'true'

from app.adapters.base_adapter import NoticeAdapter, RawNoticeDto
from typing import List


class MockParseAdapter(NoticeAdapter):
    def __init__(self):
        super().__init__()
        self.board_code = 'TEST'

    def fetch_latest_notices(self) -> List[RawNoticeDto]:
        return []

    def parse_mock(self, html: str) -> list:
        soup = BeautifulSoup(html, 'html.parser')
        return self._parse_table_rows(soup)


class TestSimulationMode(unittest.TestCase):
    """R-1 시뮬레이션 모드 Mock HTML 파싱 테스트"""

    MOCK_HTML = """
    <table class="board-table">
      <tr><th>번호</th><th>제목</th></tr>
      <tr><td>1</td><td><a href="/board/1">장학금 신청 안내</a></td></tr>
    </table>
    """

    def test_mock_html_parsing(self):
        adapter = MockParseAdapter()
        notices = adapter.parse_mock(self.MOCK_HTML)
        self.assertEqual(len(notices), 1)
        self.assertIn('장학금', notices[0]['title'])

    def test_syu_itembx_parsing(self):
        adapter = MockParseAdapter()
        html = """
        <a class="itembx" href="https://www.syu.ac.kr/blog/2026-scholarship-notice/">
          <span class="md_cate">학적</span>
          <span class="tit">2026-2학기 국가장학금 신청 안내</span>
        </a>
        """
        notices = adapter.parse_mock(html)
        self.assertEqual(len(notices), 1)
        self.assertIn('장학금', notices[0]['title'])
        self.assertEqual(notices[0]['native_id'], '2026-scholarship-notice')

    def test_mock_data_file_exists(self):
        mock_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 'mock_data'
        )
        self.assertTrue(os.path.exists(os.path.join(mock_dir, 'default.html')))
        self.assertTrue(os.path.exists(os.path.join(mock_dir, 'detail.html')))

    def test_detail_content_from_mock(self):
        adapter = MockParseAdapter()
        content = adapter._fetch_detail_content('http://mock/detail', '제목')
        self.assertIn('장학금', content)
        self.assertGreater(len(content), len('제목'))


if __name__ == '__main__':
    unittest.main()
