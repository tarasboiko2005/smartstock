from pydantic import BaseModel, PositiveInt
from uuid import UUID


class SaleCreateDTO(BaseModel):
    product_id: UUID
    quantity: PositiveInt


class ProductDTO(BaseModel):
    id: UUID
    sku: str
    name: str
    current_stock: int

    class Config:
        from_attributes = True


class ProductAnalyticsDTO(BaseModel):
    product_id: UUID
    current_stock: int
    out_of_stock_date: str | None = None
    forecast_status: str = "Success"
