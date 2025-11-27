import logging
from app.agents import (
    bill_agent,
    discharge_agent,
    id_agent,
    pharmacy_agent
)

logger = logging.getLogger(__name__)

class AgentRouter:
    
    def __init__(self):
        self.agents = {
            "bill": bill_agent,
            "discharge_summary": discharge_agent,
            "id_card": id_agent,
            "pharmacy_bill": pharmacy_agent,
        }
    
    async def route_and_extract(self, document_type: str, text: str) -> dict:
        logger.info(f"Routing document type: {document_type}")
        
        agent = self.agents.get(document_type)
        
        if not agent:
            logger.warning(f"No agent available for document type: {document_type}")
            return {
                "error": f"No extraction agent available for type: {document_type}",
                "document_type": document_type
            }
        
        try:
            extracted_data = await agent.process(text)
            return extracted_data
        except Exception as e:
            logger.error(f"Agent routing failed for {document_type}: {str(e)}")
            return {
                "error": str(e),
                "document_type": document_type
            }

agent_router = AgentRouter()