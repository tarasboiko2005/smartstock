from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class Sale:
    product_id: UUID
    quantity: int
    sale_date: datetime = field(default_factory=datetime.utcnow)
    id: UUID = field(default_factory=uuid4)


class Product:
    def __init__(
        self,
        sku: str,
        name: str,
        current_stock: int,
        user_id: UUID,
        id: UUID = None,
    ):
        self.id = id or uuid4()
        self.user_id = user_id
        self.sku = sku
        self.name = name
        self.current_stock = current_stock

    def add_sale(self, quantity: int) -> Sale:
        if quantity <= 0:
            raise ValueError("Sale quantity must be positive")
        
        if self.current_stock < quantity:
            raise ValueError(f"Insufficient stock for product {self.sku}. Current: {self.current_stock}, Requested: {quantity}")
        
        self.current_stock -= quantity
        
        return Sale(
            product_id=self.id,
            quantity=quantity
        )
