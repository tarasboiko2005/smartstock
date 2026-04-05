from abc import ABC, abstractmethod
from uuid import UUID
from .entities import User

class IUserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        """Fetch user by ID."""
        pass

    @abstractmethod
    async def get_by_chat_id(self, chat_id: int) -> User | None:
        """Fetch user by Telegram chat ID."""
        pass

    @abstractmethod
    async def get_by_otp(self, otp: str) -> User | None:
        """Fetch user by Telegram OTP."""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Fetch user by email."""
        pass

    @abstractmethod
    async def save(self, user: User) -> None:
        """Persist user."""
        pass

    @abstractmethod
    async def list_active_users(self) -> list[User]:
        """List all active users."""
        pass
