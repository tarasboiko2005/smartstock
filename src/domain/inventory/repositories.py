from abc import ABC, abstractmethod
from uuid import UUID
from .entities import Product, Sale


class IProductRepository(ABC):
    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Product | None:
        """Fetch a product by its ID."""
        pass

    @abstractmethod
    async def list_by_user_id(self, user_id: UUID) -> list[Product]:
        """Fetch all products for a specific user."""
        pass

    @abstractmethod
    async def get_by_sku(self, sku: str) -> Product | None:
        """Fetch a product by its SKU."""
        pass

    @abstractmethod
    async def save(self, product: Product) -> None:
        """Persist a product's state."""
        pass


class IUserRepository(ABC):
    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Fetch user by email."""
        pass

    @abstractmethod
    async def save(self, user: User) -> None:
        """Persist user."""
        pass


class ISaleRepository(ABC):
    @abstractmethod
    async def save(self, sale: Sale) -> None:
        """Persist a sale record."""
        pass

    @abstractmethod
    async def list_by_product_id(self, product_id: UUID, days_limit: int) -> list[Sale]:
        """Fetch sales for a product within the last N days."""
        pass
