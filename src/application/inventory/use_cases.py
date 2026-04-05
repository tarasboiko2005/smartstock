from uuid import UUID
from datetime import datetime, timedelta
from src.domain.inventory.repositories import IProductRepository, ISaleRepository
from src.domain.inventory.services import StockForecaster
from src.application.inventory.dtos import SaleCreateDTO, ProductAnalyticsDTO
from src.infrastructure.ai.gemini_service import GeminiParserService


class RecordSaleUseCase:
    def __init__(
        self, 
        product_repository: IProductRepository,
        sale_repository: ISaleRepository
    ):
        self.product_repository = product_repository
        self.sale_repository = sale_repository

    async def execute(self, sale_data: SaleCreateDTO) -> None:
        # 1. Fetch the product
        product = await self.product_repository.get_by_id(sale_data.product_id)
        if not product:
            raise ValueError(f"Product with ID {sale_data.product_id} not found")

        # 2. Add sale (this validates stock and updates current_stock)
        sale = product.add_sale(sale_data.quantity)

        # 3. Save the updated product and the sale record
        await self.product_repository.save(product)
        await self.sale_repository.save(sale)


class GetProductAnalyticsUseCase:
    def __init__(
        self,
        product_repository: IProductRepository,
        sale_repository: ISaleRepository,
        forecaster: StockForecaster
    ):
        self.product_repository = product_repository
        self.sale_repository = sale_repository
        self.forecaster = forecaster

    async def execute(self, product_id: UUID) -> ProductAnalyticsDTO:
        # 1. Fetch product
        product = await self.product_repository.get_by_id(product_id)
        if not product:
            raise ValueError(f"Product with ID {product_id} not found")

        # 2. Fetch last 30 days of sales
        sales = await self.sale_repository.list_by_product_id(product_id, days_limit=30)
        
        # 3. Predict out of stock date
        forecast_result = self.forecaster.predict_out_of_stock_date(product, sales)

        if isinstance(forecast_result, str):
            return ProductAnalyticsDTO(
                product_id=product_id,
                current_stock=product.current_stock,
                forecast_status=forecast_result
            )
        
        return ProductAnalyticsDTO(
            product_id=product_id,
            current_stock=product.current_stock,
            out_of_stock_date=forecast_result.isoformat(),
            forecast_status="Success"
        )


from src.infrastructure.ai.gemini_service import GeminiParserService
from src.infrastructure.parsers.universal_parser import UniversalParser


class RecordSaleUseCase:
    ...

class GetProductAnalyticsUseCase:
    ...

class ProcessUnstructuredMessageUseCase:
    def __init__(
        self,
        product_repository: IProductRepository,
        sale_repository: ISaleRepository,
        gemini_service: GeminiParserService
    ):
        self.product_repository = product_repository
        self.sale_repository = sale_repository
        self.gemini_service = gemini_service

    async def execute(self, text: str, user_id: UUID) -> list[dict]:
        """
        Extract sales records from text using Gemini and update the DB.
        """
        extracted_data = await self.gemini_service.extract_sales(text)
        results = []

        for item in extracted_data:
            sku = item.get("sku")
            quantity = item.get("quantity")
            
            if not sku or not quantity:
                continue
                
            # Attempt to find the product by SKU for this specific user
            product = await self.product_repository.get_by_sku(sku, user_id=user_id)
            
            if product:
                try:
                    # Update product stock and create sale record
                    qty = int(float(quantity)) if isinstance(quantity, (str, float)) else int(quantity)
                    sale = product.add_sale(qty)
                    
                    await self.product_repository.save(product)
                    await self.sale_repository.save(sale)
                    
                    results.append({
                        "status": "success",
                        "sku": sku,
                        "product_name": product.name,
                        "quantity": qty
                    })
                except Exception as e:
                    results.append({
                        "status": "error",
                        "sku": sku,
                        "product_name": product.name,
                        "message": str(e)
                    })
            else:
                results.append({
                    "status": "ignored",
                    "sku": sku,
                    "message": f"Product with SKU '{sku}' not found"
                })
        
        return results


class SmartImportUseCase:
    def __init__(
        self,
        product_repository: IProductRepository,
        sale_repository: ISaleRepository,
        universal_parser: UniversalParser
    ):
        self.product_repository = product_repository
        self.sale_repository = sale_repository
        self.universal_parser = universal_parser

    async def execute(self, file_content: bytes, file_name: str, user_id: UUID) -> list[dict]:
        """
        Parse any uploaded file and update the inventory records.
        """
        extracted_data = await self.universal_parser.parse_file(file_content, file_name)
        results = []

        for item in extracted_data:
            sku = item.get("sku")
            quantity = item.get("quantity")
            
            if not sku or not quantity:
                continue
            
            # Find product by SKU for the specific user
            product = await self.product_repository.get_by_sku(sku, user_id=user_id)
            
            if product:
                try:
                    # Logic to convert strings to ints if needed
                    qty = int(float(quantity)) if isinstance(quantity, (str, float)) else int(quantity)
                    
                    sale = product.add_sale(qty)
                    
                    await self.product_repository.save(product)
                    await self.sale_repository.save(sale)
                    
                    results.append({
                        "status": "success",
                        "sku": sku,
                        "product_name": product.name,
                        "quantity": qty
                    })
                except Exception as e:
                    results.append({
                        "status": "error",
                        "sku": sku,
                        "product_name": product.name,
                        "message": str(e)
                    })
            else:
                results.append({
                    "status": "ignored",
                    "sku": sku,
                    "message": f"Product with SKU '{sku}' not found"
                })
        
        return results
