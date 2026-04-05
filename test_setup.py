import asyncio
import uuid
from datetime import datetime, timedelta
from src.infrastructure.database import AsyncSessionLocal, engine, Base
from src.infrastructure.persistence.models import ProductModel, SaleModel, UserModel


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


async def seed_data():
    async with AsyncSessionLocal() as session:
        user_id = uuid.uuid4()
        test_user = UserModel(
            id=user_id,
            email="user@email.com",
            telegram_chat_id=123456789, # Mock chat ID
            is_active=True
        )
        session.add(test_user)
        await session.flush()

        product_id = uuid.uuid4()
        new_product = ProductModel(
            id=product_id,
            user_id=user_id,
            sku="IPHONE-15-PRO",
            name="iPhone 15 Pro",
            current_stock=10
        )
        session.add(new_product)

        # Add 5 sales over the last 5 days to trigger the forecaster (> 2 sales)
        # 10 units total sold in 30 days -> ADS = 10/30 = 0.33
        # 10 / 0.33 = 30 days until out of stock.
        # Let's increase sales to trigger < 7 days alert.
        # Need ADS > 10 / 7 = 1.42. 1.42 * 30 = 42.6 total units in 30 days.
        for i in range(10):
            sale = SaleModel(
                id=uuid.uuid4(),
                product_id=product_id,
                quantity=5, # 50 units total
                sale_date=datetime.utcnow() - timedelta(days=i)
            )
            session.add(sale)

        await session.commit()
        print(f"Database initialized and seeded.")
        print(f"User ID: {user_id}")
        print(f"User Email: user@email.com")
        print(f"Product ID: {product_id}")
        print(f"SKU: IPHONE-15-PRO")
        print(f"Current Stock: 10")
        print(f"Sales seeded: 10 records (5 units each)")
        print(f"Forecast: Should be < 7 days (Low stock alert triggered)")


async def main():
    await init_db()
    await seed_data()
    # Explicitly dispose the engine to ensure loops are cleaned up if any
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
