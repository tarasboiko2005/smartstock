from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from datetime import datetime, timedelta
from src.domain.inventory.entities import Product, Sale
from src.domain.users.entities import User
from src.domain.inventory.repositories import IProductRepository, ISaleRepository, IUserRepository
from src.infrastructure.persistence.models import ProductModel, SaleModel, UserModel


class SqlAlchemyProductRepository(IProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, product_id: UUID) -> Product | None:
        result = await self.session.get(ProductModel, product_id)
        if not result:
            return None
        
        return Product(
            id=result.id,
            user_id=result.user_id,
            sku=result.sku,
            name=result.name,
            current_stock=result.current_stock
        )

    async def list_by_user_id(self, user_id: UUID) -> list[Product]:
        query = select(ProductModel).where(ProductModel.user_id == user_id)
        result = await self.session.execute(query)
        db_products = result.scalars().all()
        return [
            Product(
                id=p.id,
                user_id=p.user_id,
                sku=p.sku,
                name=p.name,
                current_stock=p.current_stock
            ) for p in db_products
        ]

    async def get_by_sku(self, sku: str, user_id: UUID = None) -> Product | None:
        query = select(ProductModel).where(ProductModel.sku == sku)
        if user_id:
            query = query.where(ProductModel.user_id == user_id)
        
        result = await self.session.execute(query)
        p = result.scalar_one_or_none()
        if not p:
            return None
        
        return Product(
            id=p.id,
            user_id=p.user_id,
            sku=p.sku,
            name=p.name,
            current_stock=p.current_stock
        )

    async def save(self, product: Product) -> None:
        # Check if the product model already exists in the session/DB
        db_product = await self.session.get(ProductModel, product.id)
        
        if db_product:
            # Update existing
            db_product.user_id = product.user_id
            db_product.sku = product.sku
            db_product.name = product.name
            db_product.current_stock = product.current_stock
        else:
            # Create new
            db_product = ProductModel(
                id=product.id,
                user_id=product.user_id,
                sku=product.sku,
                name=product.name,
                current_stock=product.current_stock
            )
            self.session.add(db_product)
        
        await self.session.flush()


class SqlAlchemySaleRepository(ISaleRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, sale: Sale) -> None:
        db_sale = SaleModel(
            id=sale.id,
            product_id=sale.product_id,
            quantity=sale.quantity,
            sale_date=sale.sale_date
        )
        self.session.add(db_sale)
        await self.session.flush()

    async def list_by_product_id(self, product_id: UUID, days_limit: int) -> list[Sale]:
        start_date = datetime.utcnow() - timedelta(days=days_limit)
        query = select(SaleModel).where(
            SaleModel.product_id == product_id,
            SaleModel.sale_date >= start_date
        )
        result = await self.session.execute(query)
        db_sales = result.scalars().all()
        
        return [
            Sale(
                id=s.id,
                product_id=s.product_id,
                quantity=s.quantity,
                sale_date=s.sale_date
            ) for s in db_sales
        ]


class SqlAlchemyUserRepository(IUserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        db_user = await self.session.get(UserModel, user_id)
        if not db_user:
            return None
        return User(
            id=db_user.id,
            email=db_user.email,
            telegram_chat_id=db_user.telegram_chat_id,
            telegram_otp=db_user.telegram_otp,
            is_active=db_user.is_active
        )

    async def get_by_chat_id(self, chat_id: int) -> User | None:
        query = select(UserModel).where(UserModel.telegram_chat_id == chat_id)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        if not db_user:
            return None
        return User(
            id=db_user.id,
            email=db_user.email,
            telegram_chat_id=db_user.telegram_chat_id,
            telegram_otp=db_user.telegram_otp,
            is_active=db_user.is_active
        )

    async def get_by_otp(self, otp: str) -> User | None:
        query = select(UserModel).where(UserModel.telegram_otp == otp)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        if not db_user:
            return None
        return User(
            id=db_user.id,
            email=db_user.email,
            telegram_chat_id=db_user.telegram_chat_id,
            telegram_otp=db_user.telegram_otp,
            is_active=db_user.is_active
        )

    async def get_by_email(self, email: str) -> User | None:
        query = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(query)
        db_user = result.scalar_one_or_none()
        if not db_user:
            return None
        return User(
            id=db_user.id,
            email=db_user.email,
            telegram_chat_id=db_user.telegram_chat_id,
            telegram_otp=db_user.telegram_otp,
            is_active=db_user.is_active
        )

    async def save(self, user: User) -> None:
        db_user = await self.session.get(UserModel, user.id)
        if db_user:
            db_user.email = user.email
            db_user.telegram_chat_id = user.telegram_chat_id
            db_user.telegram_otp = user.telegram_otp
            db_user.is_active = user.is_active
        else:
            db_user = UserModel(
                id=user.id,
                email=user.email,
                telegram_chat_id=user.telegram_chat_id,
                telegram_otp=user.telegram_otp,
                is_active=user.is_active
            )
            self.session.add(db_user)
        await self.session.flush()

    async def list_active_users(self) -> list[User]:
        query = select(UserModel).where(UserModel.is_active == True)
        result = await self.session.execute(query)
        db_users = result.scalars().all()
        return [
            User(
                id=u.id,
                email=u.email,
                telegram_chat_id=u.telegram_chat_id,
                telegram_otp=u.telegram_otp,
                is_active=u.is_active
            ) for u in db_users
        ]
