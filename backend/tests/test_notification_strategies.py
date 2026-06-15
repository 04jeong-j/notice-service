import unittest
from unittest.mock import patch, MagicMock
from app.services.notification_strategies import (
    DiscordNotificationStrategy,
    TelegramNotificationStrategy,
)


class TestNotificationStrategies(unittest.TestCase):
    """Strategy 패턴 알림 전송 단위 테스트"""

    @patch('app.services.notification_strategies.requests.post')
    def test_discord_strategy_success(self, mock_post):
        mock_post.return_value = MagicMock(status_code=204)
        strategy = DiscordNotificationStrategy()
        result = strategy.send(
            'https://discord.com/api/webhooks/test',
            'Test Title', '장학금', 'https://example.com'
        )
        self.assertTrue(result)
        mock_post.assert_called_once()

    @patch('app.services.notification_strategies.requests.post')
    def test_discord_strategy_failure(self, mock_post):
        mock_post.return_value = MagicMock(status_code=500)
        strategy = DiscordNotificationStrategy()
        result = strategy.send(
            'https://discord.com/api/webhooks/test',
            'Test Title', '장학금', 'https://example.com'
        )
        self.assertFalse(result)

    @patch('app.services.notification_strategies.requests.post')
    def test_telegram_strategy(self, mock_post):
        mock_post.return_value = MagicMock(status_code=200)
        strategy = TelegramNotificationStrategy()
        result = strategy.send('123456', 'Test', '키워드', 'https://example.com')
        self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()
