import logging
from openai import OpenAI
from anthropic import Anthropic
from app.config import settings
import json

logger = logging.getLogger(__name__)

class LLMService:
    """Service for interacting with LLM providers"""
    
    def __init__(self):
        self.provider = settings.llm_provider
        
        if self.provider == "openai":
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = settings.model_name
        elif self.provider == "anthropic":
            self.client = Anthropic(api_key=settings.anthropic_api_key)
            self.model = settings.model_name
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def generate_completion(self, prompt: str, system_prompt: str = None, 
                                  temperature: float = 0.0, 
                                  json_mode: bool = True) -> str:
        """
        Generate completion from LLM
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            temperature: Temperature for generation (0.0 = deterministic)
            json_mode: Force JSON output
            
        Returns:
            Generated text
        """
        try:
            if self.provider == "openai":
                return await self._openai_completion(prompt, system_prompt, temperature, json_mode)
            elif self.provider == "anthropic":
                return await self._anthropic_completion(prompt, system_prompt, temperature)
        except Exception as e:
            logger.error(f"LLM generation error: {str(e)}")
            raise
    
    async def _openai_completion(self, prompt: str, system_prompt: str, 
                                 temperature: float, json_mode: bool) -> str:
        """OpenAI completion"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        
        # JSON mode for newer models
        if json_mode and "gpt-4" in self.model.lower():
            kwargs["response_format"] = {"type": "json_object"}
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    
    async def _anthropic_completion(self, prompt: str, system_prompt: str, 
                                    temperature: float) -> str:
        """Anthropic Claude completion"""
        kwargs = {
            "model": self.model,
            "max_tokens": 4096,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        if system_prompt:
            kwargs["system"] = system_prompt
        
        response = self.client.messages.create(**kwargs)
        return response.content[0].text

# Singleton instance
llm_service = LLMService()