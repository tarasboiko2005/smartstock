from datetime import datetime
from src.domain.inventory.repositories import IProductRepository, ISaleRepository
from src.domain.inventory.services import StockForecaster
from src.domain.notifications.interfaces import INotificationService
from src.domain.users.repositories import IUserRepository
from uuid import UUID


class NotifyUserStockLevelsUseCase:
    def __init__(
        self,
        user_repository: IUserRepository,
        product_repository: IProductRepository,
        sale_repository: ISaleRepository,
        forecaster: StockForecaster,
        notification_service: INotificationService
    ):
        self.user_repository = user_repository
        self.product_repository = product_repository
        self.sale_repository = sale_repository
        self.forecaster = forecaster
        self.notification_service = notification_service

    async def execute(self, user_id: UUID) -> int:
        """
        Check stock for all products of a user and notify them if necessary.
        Returns the number of notifications sent.
        """
        user = await self.user_repository.get_by_id(user_id)
        if not user or not user.telegram_chat_id or not user.is_active:
            return 0

        products = await self.product_repository.list_by_user_id(user_id)
        notifications_sent = 0

        for product in products:
            sales = await self.sale_repository.list_by_product_id(product.id, days_limit=30)
            forecast = self.forecaster.predict_out_of_stock_date(product, sales)

            # If forecast is a datetime and it's within the next 7 days
            if isinstance(forecast, datetime):
                days_left = (forecast - datetime.utcnow()).days
                if days_left < 7:
                    message = (
                        f"⚠️ <b>Low Stock Alert!</b>\n\n"
                        f"Product: {product.name}\n"
                        f"SKU: {product.sku}\n"
                        f"Current Stock: {product.current_stock}\n"
                        f"Estimated empty in: <b>{days_left} days</b> ({forecast.strftime('%Y-%m-%d')})\n\n"
                        f"Please restock soon!"
                    )
                    await self.notification_service.send_message(user.telegram_chat_id, message)
                    notifications_sent += 1
        
        return notifications_sent


class NotifyAllUsersStockLevelsUseCase:
    """
    Background logic to check all users and notify them.
    """
    def __init__(self, user_repository: IUserRepository, single_user_use_case: NotifyUserStockLevelsUseCase):
        self.user_repository = user_repository
        self.single_user_use_case = single_user_use_case

    async def execute(self) -> int:
        users = await self.user_repository.list_active_users()
        total_notifications = 0
        for user in users:
            if user.telegram_chat_id:
                total_notifications += await self.single_user_use_case.execute(user.id)
        return total_notifications


class GlobalStockAlertUseCase:
    def __init__(
        self,
        user_repository: IUserRepository,
        product_repository: IProductRepository,
        sale_repository: ISaleRepository,
        forecaster: StockForecaster,
        notification_service: INotificationService
    ):
        self.user_repository = user_repository
        self.product_repository = product_repository
        self.sale_repository = sale_repository
        self.forecaster = forecaster
        self.notification_service = notification_service

    async def execute(self) -> int:
        """
        Check all active users and send them a consolidated stock report.
        """
        users = await self.user_repository.list_active_users()
        total_reports_sent = 0

        for user in users:
            if not user.telegram_chat_id:
                continue

            low_stock_items = []
            products = await self.product_repository.list_by_user_id(user.id)

            for product in products:
                sales = await self.sale_repository.list_by_product_id(product.id, days_limit=30)
                forecast = self.forecaster.predict_out_of_stock_date(product, sales)

                if isinstance(forecast, datetime):
                    days_left = (forecast - datetime.utcnow()).days
                    if days_left < 7:
                        low_stock_items.append({
                            "sku": product.sku,
                            "days": days_left
                        })

            if low_stock_items:
                report_items = "\n".join([f"⚠️ SKU: {item['sku']} — закінчиться за {item['days']} дні." for item in low_stock_items])
                message = (
                    "📊 <b>Ранковий звіт залишків:</b>\n"
                    f"{report_items}\n\n"
                    "Поповніть запаси!"
                )
                await self.notification_service.send_message(user.telegram_chat_id, message)
                total_reports_sent += 1

        return total_reports_sent
