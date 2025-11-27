import logging
from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class PharmacyAgent(BaseAgent):
    """Agent for extracting data from pharmacy bills"""
    
    def __init__(self):
        super().__init__("PharmacyAgent")
    
    async def process(self, text: str, **kwargs) -> dict:
        """
        Extract structured data from pharmacy bill
        
        Returns:
            dict: {
                "patient_name": str,
                "pharmacy_name": str,
                "prescription_date": str (YYYY-MM-DD),
                "medications": [{"name": str, "quantity": str, "amount": float}],
                "total_amount": float
            }
        """
        logger.info("Extracting pharmacy bill data")
        
        system_prompt = """You are a pharmacy billing expert. Extract structured data from pharmacy bills.
Always respond with valid JSON only. Use null for missing values."""
        
        prompt = f"""Extract all relevant information from this pharmacy bill.

Pharmacy bill text:
{text}

Extract and return JSON in this exact format:
{{
  "patient_name": "patient name or null",
  "pharmacy_name": "pharmacy name or null",
  "prescription_date": "YYYY-MM-DD or null",
  "prescription_number": "Rx number or null",
  "medications": [
    {{
      "name": "medication name",
      "quantity": "quantity (e.g., '30 tablets')",
      "amount": 0.0,
      "prescriber": "doctor name or null"
    }}
  ],
  "total_amount": 0.0,
  "currency": "USD"
}}

Important:
- Extract ALL medications
- Format dates as YYYY-MM-DD
- Extract amounts as floats
- Use null for missing fields
"""
        
        try:
            response = await self._call_llm(prompt, system_prompt)
            result = self._parse_json_response(response)
            
            # Validate amounts
            if result.get("total_amount"):
                result["total_amount"] = float(result["total_amount"])
            
            if result.get("medications"):
                for med in result["medications"]:
                    if med.get("amount"):
                        med["amount"] = float(med["amount"])
            
            logger.info(f"Successfully extracted pharmacy data for {result.get('patient_name', 'unknown')}")
            return result
            
        except Exception as e:
            logger.error(f"Pharmacy bill extraction failed: {str(e)}")
            return {
                "patient_name": None,
                "pharmacy_name": None,
                "prescription_date": None,
                "medications": [],
                "total_amount": None,
                "error": str(e)
            }

# Singleton
pharmacy_agent = PharmacyAgent()