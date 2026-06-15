import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['TESTING'] = 'true'

from app import create_app, db

app = create_app()


class TestNotificationService(unittest.TestCase):
    """FR-09, FR-10 NotificationService 단위 테스트"""

    def setUp(self):
        self.ctx = app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_already_notified_false_when_no_history(self):
        from app.services.notification_service import NotificationService
        result = NotificationService.already_notified(1, 1, 1)
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()
