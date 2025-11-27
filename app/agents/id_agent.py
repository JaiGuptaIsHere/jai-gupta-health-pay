import logging
from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class IDAgent(BaseAgent):
    """Agent for extracting data from insurance ID cards"""
    
    def __init__(self):
        super().__init__("IDAgent")
    
    async def process(self, text: str, **kwargs) -> dict:
        """
        Extract structured data from insurance ID card
        
        Returns:
            dict: {
                "policy_number": str,
                "patient_name": str,
                "date_of_birth": str (YYYY-MM-DD),
                "insurance_provider": str,
                "coverage_type": str,
                "group_number": str,
                "effective_date": str
            }
        """
        logger.info("Extracting ID card data")
        
        system_prompt = """You are an insurance documentation expert. Extract structured data from insurance ID cards.
Always respond with valid JSON only. Use null for missing values."""
        
        prompt = f"""Extract all relevant information from this insurance ID card.

ID card text:
{text}

Extract and return JSON in this exact format:
{{
  "policy_number": "policy/member number or null",
  "patient_name": "member name or null",
  "date_of_birth": "YYYY-MM-DD or null",
  "insurance_provider": "insurance company name or null",
  "coverage_type": "type of coverage (PPO, HMO, etc.) or null",
  "group_number": "group number or null",
  "effective_date": "YYYY-MM-DD or null",
  "plan_name": "plan name or null",
  "copay_info": {{"primary_care": "amount or null", "specialist": "amount or null", "emergency": "amount or null"}},
  "phone_numbers": {{"customer_service": "number or null", "claims": "number or null"}}
}}

Important:
- Extract policy/member ID
- Format dates as YYYY-MM-DD
- Extract copay amounts if visible
- Use null for missing fields
"""
        
        try:
            response = await self._call_llm(prompt, system_prompt)
            result = self._parse_json_response(response)
            
            logger.info(f"Successfully extracted ID card data for {result.get('patient_name', 'unknown')}")
            return result
            
        except Exception as e:
            logger.error(f"ID card extraction failed: {str(e)}")
            return {
                "policy_number": None,
                "patient_name": None,
                "date_of_birth": None,
                "insurance_provider": None,
                "coverage_type": None,
                "group_number": None,
                "effective_date": None,
                "error": str(e)
            }

# Singleton
id_agent = IDAgent()