from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.infrastructure.database import get_db
from src.infrastructure.persistence.repositories import SqlAlchemyProductRepository, SqlAlchemySaleRepository
from src.application.inventory.use_cases import RecordSaleUseCase, GetProductAnalyticsUseCase
from src.application.inventory.dtos import SaleCreateDTO, ProductDTO, ProductAnalyticsDTO
from src.domain.inventory.services import StockForecaster
from src.infrastructure.persistence.models import ProductModel
from sqlalchemy import select
from uuid import UUID

router = APIRouter(prefix="/inventory", tags=["inventory"])


def get_record_sale_use_case(db: AsyncSession = Depends(get_db)) -> RecordSaleUseCase:
    product_repo = SqlAlchemyProductRepository(db)
    sale_repo = SqlAlchemySaleRepository(db)
    return RecordSaleUseCase(product_repo, sale_repo)


def get_analytics_use_case(db: AsyncSession = Depends(get_db)) -> GetProductAnalyticsUseCase:
    product_repo = SqlAlchemyProductRepository(db)
    sale_repo = SqlAlchemySaleRepository(db)
    forecaster = StockForecaster()
    return GetProductAnalyticsUseCase(product_repo, sale_repo, forecaster)


@router.post("/sales", status_code=status.HTTP_201_CREATED)
async def record_sale(
    sale_data: SaleCreateDTO,
    use_case: RecordSaleUseCase = Depends(get_record_sale_use_case)
):
    try:
        await use_case.execute(sale_data)
        return {"message": "Sale recorded successfully"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error")


@router.get("/products/{product_id}/analytics", response_model=ProductAnalyticsDTO)
async def get_product_analytics(
    product_id: UUID,
    use_case: GetProductAnalyticsUseCase = Depends(get_analytics_use_case)
):
    try:
        return await use_case.execute(product_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/products", response_model=List[ProductDTO])
async def list_products(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ProductModel))
    products = result.scalars().all()
    return products
