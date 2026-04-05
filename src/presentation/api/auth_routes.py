from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from src.infrastructure.database import get_db
from src.infrastructure.persistence.repositories import SqlAlchemyUserRepository
from src.application.users.use_cases import GenerateTelegramOTPUseCase


router = APIRouter(prefix="/auth", tags=["auth"])


def get_generate_otp_use_case(db: AsyncSession = Depends(get_db)) -> GenerateTelegramOTPUseCase:
    user_repo = SqlAlchemyUserRepository(db)
    return GenerateTelegramOTPUseCase(user_repo)


@router.get("/telegram-code")
async def get_telegram_code(
    user_id: UUID, # In a real app, this would be from the authenticated session
    use_case: GenerateTelegramOTPUseCase = Depends(get_generate_otp_use_case)
):
    """
    Generate and return a 6-digit code for the user to link their Telegram account.
    """
    try:
        code = await use_case.execute(user_id)
        return {"code": code}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
