import json
import logging
from app.config import settings
from app.ollama_client import ollama_client
from app.prompts import SYSTEM_PROMPT_CLASSIFIER
from app.schemas import ModelClassification

logger = logging.getLogger(__name__)

class ModelRouter:
    def classify_intent(self, statement: str) -> ModelClassification:
        """
        Classify the user's intent using a lightweight model (phi3) or heuristic.
        Here we use phi3 as requested for classification.
        """
        try:
            # Use phi3 for intent classification
            response = ollama_client.generate(
                model=settings.MODEL_INTENT,
                prompt=statement,
                system=SYSTEM_PROMPT_CLASSIFIER,
                format="json"
            )
            
            response_text = response.get("response", "{}")
            data = json.loads(response_text)
            
            domain = data.get("domain", "general_ai")
            task = data.get("task", "general_query")
            
            # Fallback normalization
            if domain not in ["coding", "gym_fitness", "general_ai"]:
                domain = "general_ai"
                
            return ModelClassification(domain=domain, task=task)
            
        except Exception as e:
            logger.error(f"Classification failed: {e}")
            # Fallback to general_ai if classification fails
            return ModelClassification(domain="general_ai", task="general_query")

    def get_model_for_intent(self, classification: ModelClassification) -> str:
        """
        Route to the appropriate model based on classification.
        """
        domain = classification.domain
        task = classification.task.lower()
        
        if domain == "coding":
            return settings.MODEL_CODING
        
        if task in ["classification", "validation"]:
            return settings.MODEL_INTENT
            
        return settings.MODEL_MAIN

model_router = ModelRouter()
