from datetime import datetime, timedelta
from typing import List
from .entities import Product, Sale


class StockForecaster:
    """
    Domain service for stock forecasting.
    """

    def predict_out_of_stock_date(
        self, 
        product: Product, 
        sales_history: List[Sale],
        period_days: int = 30
    ) -> datetime | str:
        """
        Calculates the predicted date when the product stock will reach zero.
        """
        if len(sales_history) < 3:
            return "Insufficient data"

        total_sold = sum(sale.quantity for sale in sales_history)
        
        # Calculate Average Daily Sales (ADS) over the period
        average_daily_sales = total_sold / period_days

        if average_daily_sales <= 0:
            return "No recent sales"

        # Days until out of stock = current_stock / ADS
        days_until_out_of_stock = product.current_stock / average_daily_sales
        
        # Return predicted date
        return datetime.utcnow() + timedelta(days=days_until_out_of_stock)
