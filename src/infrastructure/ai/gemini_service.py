import json
import google.generativeai as genai
from src.infrastructure.config import settings


class GeminiParserService:
    def __init__(self, api_key: str = None):
        api_key = api_key or settings.GEMINI_API_KEY
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    async def extract_sales(self, text: str) -> list[dict]:
        """
        Use Gemini to extract structured sales data from unstructured text.
        Returns a list of dicts: [{"sku": str, "quantity": int, "date": str}]
        """
        prompt = (
            f"Витягни дані про продажі у форматі JSON з наступного тексту:\n\n"
            f"'{text}'\n\n"
            f"Поверни ТІЛЬКИ чистий JSON у форматі списку об'єктів:\n"
            f"[{{\"sku\": string, \"quantity\": int, \"date\": string}}]\n"
            f"Якщо дата не вказана, використовуй сьогоднішню дату.\n"
            f"Якщо SKU не вказано чітко, спробуй підібрати найбільш логічне значення або назву товару."
        )

        response = await self.model.generate_content_async(prompt)
        
        try:
            # Clean possible markdown formatting from response
            content = response.text.strip()
            if content.startswith("```json"):
                content = content.replace("```json", "", 1)
            if content.endswith("```"):
                content = content.rsplit("```", 1)[0]
            
            data = json.loads(content.strip())
            return data
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            return []
