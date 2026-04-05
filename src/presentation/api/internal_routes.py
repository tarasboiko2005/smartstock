from fastapi import APIRouter, Depends, HTTPException, Header, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database import get_db
from src.infrastructure.persistence.repositories import (
    SqlAlchemyUserRepository,
    SqlAlchemyProductRepository,
    SqlAlchemySaleRepository
)
from src.domain.inventory.services import StockForecaster
from src.infrastructure.telegram.client import TelegramNotificationService
from src.application.notifications.use_cases import NotifyUserStockLevelsUseCase, NotifyAllUsersStockLevelsUseCase


from src.infrastructure.config import settings


router = APIRouter(prefix="/internal", tags=["internal"])


def get_notify_all_users_use_case(db: AsyncSession = Depends(get_db)) -> NotifyAllUsersStockLevelsUseCase:
    user_repo = SqlAlchemyUserRepository(db)
    product_repo = SqlAlchemyProductRepository(db)
    sale_repo = SqlAlchemySaleRepository(db)
    forecaster = StockForecaster()
    notification_service = TelegramNotificationService()
    
    single_user_use_case = NotifyUserStockLevelsUseCase(
        user_repo, product_repo, sale_repo, forecaster, notification_service
    )
    
    return NotifyAllUsersStockLevelsUseCase(user_repo, single_user_use_case)


@router.post("/run-checks", status_code=status.HTTP_200_OK)
async def run_stock_checks(
    use_case: NotifyAllUsersStockLevelsUseCase = Depends(get_notify_all_users_use_case),
    x_internal_token: str = Header(...)
):
    # Simple token protection
    if x_internal_token != settings.INTERNAL_TOKEN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid token")

    notifications_sent = await use_case.execute()
    return {"message": "Stock checks completed", "notifications_sent": notifications_sent}
