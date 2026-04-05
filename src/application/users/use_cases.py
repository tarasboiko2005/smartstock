import random
import string
from src.domain.users.repositories import IUserRepository
from uuid import UUID


class GenerateTelegramOTPUseCase:
    def __init__(self, user_repository: IUserRepository):
        self.user_repository = user_repository

    async def execute(self, user_id: UUID) -> str:
        """
        Generate a random 6-digit OTP for the user and save it.
        """
        # Get user (in a real app, from the current session/auth context)
        # For simplicity, we just pass the user_id
        # We assume the user exists
        user = await self.user_repository.get_by_id(user_id) # Need get_by_id in interface too?
        if not user:
            raise ValueError("User not found")

        # Generate 6-digit numeric code
        otp = "".join(random.choices(string.digits, k=6))
        
        user.telegram_otp = otp
        await self.user_repository.save(user)
        
        return otp


class LinkTelegramChatByOTPUseCase:
    def __init__(self, user_repository: IUserRepository):
        self.user_repository = user_repository

    async def execute(self, otp: str, chat_id: int) -> bool:
        """
        Find user by OTP, link their chat id, and clear the OTP.
        """
        user = await self.user_repository.get_by_otp(otp)
        if not user:
            return False

        user.telegram_chat_id = chat_id
        user.telegram_otp = None # Clear OTP after use
        await self.user_repository.save(user)
        
        return True
