import logging
from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class DischargeAgent(BaseAgent):
    """Agent for extracting data from discharge summaries"""
    
    def __init__(self):
        super().__init__("DischargeAgent")
    
    async def process(self, text: str, **kwargs) -> dict:
        """
        Extract structured data from discharge summary
        
        Returns:
            dict: {
                "patient_name": str,
                "admission_date": str (YYYY-MM-DD),
                "discharge_date": str (YYYY-MM-DD),
                "diagnosis": str,
                "doctor_name": str,
                "hospital_name": str,
                "procedures": [str],
                "medications": [str]
            }
        """
        logger.info("Extracting discharge summary data")
        
        system_prompt = """You are a medical records expert. Extract structured data from discharge summaries.
Always respond with valid JSON only. Use null for missing values."""
        
        prompt = f"""Extract all relevant information from this discharge summary.

Discharge summary text:
{text}

Extract and return JSON in this exact format:
{{
  "patient_name": "patient full name or null",
  "admission_date": "YYYY-MM-DD or null",
  "discharge_date": "YYYY-MM-DD or null",
  "diagnosis": "primary diagnosis or null",
  "secondary_diagnoses": ["list of secondary diagnoses or empty array"],
  "doctor_name": "attending doctor name or null",
  "hospital_name": "hospital name or null",
  "procedures": ["list of procedures performed or empty array"],
  "medications": ["list of medications prescribed or empty array"],
  "patient_id": "patient ID if present or null"
}}

Important:
- Format dates as YYYY-MM-DD
- Extract all diagnoses, procedures, and medications
- Use null for missing fields
"""
        
        try:
            response = await self._call_llm(prompt, system_prompt)
            result = self._parse_json_response(response)
            
            logger.info(f"Successfully extracted discharge data for {result.get('patient_name', 'unknown')}")
            return result
            
        except Exception as e:
            logger.error(f"Discharge summary extraction failed: {str(e)}")
            return {
                "patient_name": None,
                "admission_date": None,
                "discharge_date": None,
                "diagnosis": None,
                "doctor_name": None,
                "hospital_name": None,
                "procedures": [],
                "medications": [],
                "error": str(e)
            }

discharge_agent = DischargeAgent()