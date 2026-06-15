from abc import ABC, abstractmethod
import os
import requests


class NotificationStrategy(ABC):
    """알림 플랫폼 전송 전략 인터페이스 (Strategy Pattern)"""

    @abstractmethod
    def send(self, token: str, title: str, keyword_text: str, url: str) -> bool:
        pass


class DiscordNotificationStrategy(NotificationStrategy):
    TIMEOUT = 5

    def send(self, token: str, title: str, keyword_text: str, url: str) -> bool:
        payload = {
            "content": "🔔 새로운 공지사항 도착!",
            "embeds": [{
                "title": title,
                "description": f"키워드: {keyword_text}",
                "url": url,
                "color": 5814783
            }]
        }
        try:
            response = requests.post(token, json=payload, timeout=self.TIMEOUT)
            return response.status_code in [200, 204]
        except Exception as e:
            print(f"Discord send error: {e}")
            return False


class TelegramNotificationStrategy(NotificationStrategy):
    TIMEOUT = 5

    def send(self, token: str, title: str, keyword_text: str, url: str) -> bool:
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN', token)
        chat_id = token if not token.startswith('bot') else os.getenv('TELEGRAM_CHAT_ID', token)
        message = f"🔔 {title}\n키워드: {keyword_text}\n링크: {url}"
        try:
            response = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": chat_id, "text": message},
                timeout=self.TIMEOUT
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Telegram send error: {e}")
            return False
