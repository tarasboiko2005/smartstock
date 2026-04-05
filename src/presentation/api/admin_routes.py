from fastapi import APIRouter, Depends, HTTPException, Header, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database import get_db
from src.infrastructure.config import settings
from src.infrastructure.persistence.repositories import (
    SqlAlchemyUserRepository,
    SqlAlchemyProductRepository,
    SqlAlchemySaleRepository
)
from src.domain.inventory.services import StockForecaster
from src.infrastructure.telegram.client import TelegramNotificationService
from src.application.notifications.use_cases import GlobalStockAlertUseCase


router = APIRouter(prefix="/admin", tags=["admin"])


def get_global_stock_alert_use_case(db: AsyncSession = Depends(get_db)) -> GlobalStockAlertUseCase:
    user_repo = SqlAlchemyUserRepository(db)
    product_repo = SqlAlchemyProductRepository(db)
    sale_repo = SqlAlchemySaleRepository(db)
    forecaster = StockForecaster()
    notification_service = TelegramNotificationService()
    
    return GlobalStockAlertUseCase(
        user_repo, product_repo, sale_repo, forecaster, notification_service
    )


@router.post("/run-check-now", status_code=status.HTTP_200_OK)
async def run_check_now_admin(
    use_case: GlobalStockAlertUseCase = Depends(get_global_stock_alert_use_case),
    x_admin_key: str = Header(...)
):
    """
    Manually trigger global stock check for all users.
    """
    if x_admin_key != settings.ADMIN_API_KEY:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid admin key")

    try:
        reports_sent = await use_case.execute()
        return {"message": "Global stock check completed", "reports_sent": reports_sent}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Internal Server Error: {str(e)}"
        )
