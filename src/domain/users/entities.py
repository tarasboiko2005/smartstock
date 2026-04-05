from dataclasses import dataclass, field
from uuid import UUID, uuid4

@dataclass
class User:
    email: str
    telegram_chat_id: int | None = None
    telegram_otp: str | None = None
    is_active: bool = True
    id: UUID = field(default_factory=uuid4)
