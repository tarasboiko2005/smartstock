import pandas as pd
from pypdf import PdfReader
from docx import Document
from io import BytesIO
from src.infrastructure.ai.gemini_service import GeminiParserService


class UniversalParser:
    def __init__(self, gemini_service: GeminiParserService):
        self.gemini_service = gemini_service

    async def parse_file(self, file_content: bytes, file_name: str) -> list[dict]:
        """
        Parse structured (CSV/Excel) or unstructured (PDF/Word/Text) files.
        """
        if file_name.endswith('.csv'):
            df = pd.read_csv(BytesIO(file_content))
            return self._df_to_sales_list(df)
        
        elif file_name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(BytesIO(file_content))
            return self._df_to_sales_list(df)
            
        elif file_name.endswith(('.pdf', '.docx', '.txt')):
            text = self._extract_text(file_content, file_name)
            return await self.gemini_service.extract_sales(text)
            
        return []

    def _df_to_sales_list(self, df: pd.DataFrame) -> list[dict]:
        """
        Convert pandas DataFrame to a standardized sales list.
        Expects columns loosely matching 'sku', 'quantity', 'date'.
        """
        # Simple mapping/cleaning logic
        df.columns = [c.lower().strip() for c in df.columns]
        
        # Try to find best matches for columns
        sku_col = next((c for c in df.columns if 'sku' in c or 'item' in c or 'product' in c), None)
        qty_col = next((c for c in df.columns if 'qty' in c or 'quantity' in c or 'amount' in c or 'count' in c), None)
        date_col = next((c for c in df.columns if 'date' in c or 'time' in c), None)
        
        if not sku_col or not qty_col:
            return []
            
        sales = []
        for _, row in df.iterrows():
            sales.append({
                "sku": str(row[sku_col]),
                "quantity": int(row[qty_col]),
                "date": str(row[date_col]) if date_col else None
            })
        return sales

    def _extract_text(self, content: bytes, name: str) -> str:
        if name.endswith('.txt'):
            return content.decode('utf-8', errors='ignore')
        
        elif name.endswith('.pdf'):
            reader = PdfReader(BytesIO(content))
            return "\n".join([page.extract_text() for page in reader.pages])
            
        elif name.endswith('.docx'):
            doc = Document(BytesIO(content))
            return "\n".join([p.text for p in doc.paragraphs])
            
        return ""
