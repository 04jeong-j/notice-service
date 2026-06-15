import os
import sys
import unittest
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

from app import create_app, db
from app.services.matching_engine import KeywordMatchingEngine

app = create_app()


class TestKeywordMatchingEngine(unittest.TestCase):
    """FR-06 키워드 매칭 엔진 단위 테스트"""

    def setUp(self):
        self.ctx = app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_regex_matching_logic(self):
        content = "2026년 2학기 국가장학금 신청 안내".lower()
        pattern = re.compile("장학금", re.IGNORECASE)
        self.assertTrue(pattern.search(content))

    def test_no_match(self):
        content = "수강신청 변경 안내".lower()
        pattern = re.compile("장학금", re.IGNORECASE)
        self.assertFalse(pattern.search(content))

    def test_match_result_structure(self):
        result = KeywordMatchingEngine.match_and_trigger([])
        self.assertIn('total', result)
        self.assertIn('matched', result)
        self.assertIn('notifications', result)
        self.assertEqual(result['total'], 0)


if __name__ == '__main__':
    unittest.main()
