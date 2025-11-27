import logging
from abc import ABC, abstractmethod
from app.services import llm_service
import json

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.llm = llm_service
    
    @abstractmethod
    async def process(self, text: str, **kwargs) -> dict:
    
        pass
    
    async def _call_llm(self, prompt: str, system_prompt: str = None) -> str:
        try:
            return await self.llm.generate_completion(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.0,
                json_mode=True
            )
        except Exception as e:
            logger.error(f"{self.agent_name} LLM call failed: {str(e)}")
            raise
    
    def _parse_json_response(self, response: str) -> dict:
        try:
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"{self.agent_name} JSON parsing error: {str(e)}")
            logger.error(f"Response was: {response}")
            raise ValueError(f"Failed to parse JSON response: {str(e)}")