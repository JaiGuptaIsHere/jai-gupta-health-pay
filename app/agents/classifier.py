import logging
from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class DocumentClassifier(BaseAgent):
    """Agent for classifying document types"""
    
    def __init__(self):
        super().__init__("DocumentClassifier")
    
    async def process(self, text: str, filename: str = None) -> dict:
        logger.info(f"Classifying document: {filename or 'unknown'}")
        
        system_prompt = """You are a medical document classification expert. 
Your job is to classify medical claim documents into one of these categories:
- bill: Hospital bills, medical bills, invoices
- discharge_summary: Hospital discharge summaries, medical reports
- id_card: Insurance ID cards, policy cards, member cards
- pharmacy_bill: Pharmacy receipts, prescription bills
- claim_form: Insurance claim forms, reimbursement forms
- other: Any document that doesn't fit the above categories

Respond ONLY with valid JSON. No additional text or explanation outside the JSON."""
        
        # Create truncated text (first 2000 chars to save tokens)
        truncated_text = text[:2000] if len(text) > 2000 else text
        
        prompt = f"""Classify this medical document.

Filename hint: {filename or 'not provided'}

Document text (first 2000 characters):
{truncated_text}

Analyze the content and classify it into one of these types:
- bill
- discharge_summary
- id_card
- pharmacy_bill
- claim_form
- other

Respond with JSON in this exact format:
{{
  "type": "one_of_the_types_above",
  "confidence": 0.95,
  "reasoning": "Brief explanation of why this classification"
}}"""
        
        try:
            response = await self._call_llm(prompt, system_prompt)
            result = self._parse_json_response(response)
            
            valid_types = ["bill", "discharge_summary", "id_card", "pharmacy_bill", "claim_form", "other"]
            if result.get("type") not in valid_types:
                logger.warning(f"Invalid document type returned: {result.get('type')}")
                result["type"] = "other"
                result["confidence"] = 0.5
            
            confidence = result.get("confidence", 0.5)
            result["confidence"] = max(0.0, min(1.0, float(confidence)))
            
            logger.info(f"Classification result: {result['type']} (confidence: {result['confidence']})")
            return result
            
        except Exception as e:
            logger.error(f"Classification failed: {str(e)}")
            return {
                "type": "other",
                "confidence": 0.0,
                "reasoning": f"Classification failed: {str(e)}"
            }

document_classifier = DocumentClassifier()