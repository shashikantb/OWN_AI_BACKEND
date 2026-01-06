import requests
import json
import logging
from typing import Optional, Dict, Any
from app.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.generate_endpoint = f"{self.base_url}/api/generate"

    def generate(
        self, 
        model: str, 
        prompt: str, 
        system: Optional[str] = None, 
        format: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send a generation request to Ollama.
        """
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }
        
        if system:
            payload["system"] = system
            
        if format:
            payload["format"] = format
            
        if options:
            payload["options"] = options

        try:
            logger.info(f"Sending request to Ollama model: {model}")
            response = requests.post(
                self.generate_endpoint, 
                json=payload, 
                timeout=settings.OLLAMA_TIMEOUT
            )
            response.raise_for_status()
            
            data = response.json()
            return data

        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {str(e)}")
            raise RuntimeError(f"Ollama service unavailable or error: {str(e)}")
        except json.JSONDecodeError:
            logger.error("Failed to decode Ollama response")
            raise RuntimeError("Invalid response from Ollama")

ollama_client = OllamaClient()
