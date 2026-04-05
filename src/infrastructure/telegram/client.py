import httpx
from src.domain.notifications.interfaces import INotificationService
from src.infrastructure.config import settings


class TelegramNotificationService(INotificationService):
    def __init__(self, bot_token: str = None):
        self.bot_token = bot_token or settings.TELEGRAM_BOT_TOKEN
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    async def send_message(self, chat_id: int, text: str) -> None:
        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
            except Exception as e:
                # In a real app, we would log this error
                print(f"Failed to send Telegram message: {e}")
