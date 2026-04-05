from abc import ABC, abstractmethod

class INotificationService(ABC):
    @abstractmethod
    async def send_message(self, chat_id: int, text: str) -> None:
        """Send a message to a user."""
        pass
