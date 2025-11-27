import logging
from app.agents.base_agent import BaseAgent
from datetime import date

logger = logging.getLogger(__name__)

class BillAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("BillAgent")
    
    async def process(self, text: str, **kwargs) -> dict:
        logger.info("Extracting bill data")
        
        system_prompt = """You are a medical billing expert. Extract structured data from medical bills.
Always respond with valid JSON only. Use null for missing values."""
        
        prompt = f"""Extract all relevant information from this medical bill.

Bill text:
{text}

Extract and return JSON in this exact format:
{{
  "patient_name": "patient full name or null",
  "hospital_name": "hospital/clinic name or null",
  "bill_date": "YYYY-MM-DD or null",
  "total_amount": 0.0,
  "currency": "USD",
  "items": [
    {{"description": "service/item name", "amount": 0.0}}
  ],
  "bill_number": "invoice/bill number or null",
  "patient_id": "patient ID if present or null"
}}

Important:
- Extract ALL line items if present
- Use null for missing fields
- Format dates as YYYY-MM-DD
- Extract numbers as floats (no currency symbols)
"""
        
        try:
            response = await self._call_llm(prompt, system_prompt)
            result = self._parse_json_response(response)
            
            if result.get("total_amount"):
                result["total_amount"] = float(result["total_amount"])
            
            if result.get("items"):
                for item in result["items"]:
                    if item.get("amount"):
                        item["amount"] = float(item["amount"])
            
            logger.info(f"Successfully extracted bill data for {result.get('patient_name', 'unknown')}")
            return result
            
        except Exception as e:
            logger.error(f"Bill extraction failed: {str(e)}")
            return {
                "patient_name": None,
                "hospital_name": None,
                "bill_date": None,
                "total_amount": None,
                "currency": "USD",
                "items": [],
                "error": str(e)
            }

bill_agent = BillAgent()