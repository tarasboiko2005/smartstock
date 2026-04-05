from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from src.infrastructure.database import AsyncSessionLocal
from src.infrastructure.persistence.repositories import (
    SqlAlchemyUserRepository,
    SqlAlchemyProductRepository,
    SqlAlchemySaleRepository
)
from src.domain.inventory.services import StockForecaster
from src.infrastructure.telegram.client import TelegramNotificationService
from src.application.notifications.use_cases import GlobalStockAlertUseCase


scheduler = AsyncIOScheduler()


async def run_global_stock_check():
    """
    Job and wrapper for GlobalStockAlertUseCase.
    """
    async with AsyncSessionLocal() as session:
        user_repo = SqlAlchemyUserRepository(session)
        product_repo = SqlAlchemyProductRepository(session)
        sale_repo = SqlAlchemySaleRepository(session)
        forecaster = StockForecaster()
        notification_service = TelegramNotificationService()
        
        use_case = GlobalStockAlertUseCase(
            user_repo, product_repo, sale_repo, forecaster, notification_service
        )
        
        await use_case.execute()


def setup_scheduler():
    """
    Initialize and start the scheduler.
    """
    # Daily at 9:00 AM
    trigger = CronTrigger(hour=9, minute=0)
    scheduler.add_job(run_global_stock_check, trigger, id="daily_stock_check")
    
    # Optional: also run once on startup for demo purposes?
    # scheduler.add_job(run_global_stock_check, 'date', run_date=datetime.now() + timedelta(seconds=10))
    
    scheduler.start()
