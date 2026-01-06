import json
import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas import AIRequest, AIResponse
from app.security import get_api_key
from app.model_router import model_router
from app.ollama_client import ollama_client
from app.prompts import SYSTEM_PROMPT_MAIN
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/ai/execute", response_model=AIResponse)
async def execute_ai_command(
    request: AIRequest,
    api_key: str = Depends(get_api_key)
):
    """
    Execute an AI command.
    1. Classify intent (Domain/Task).
    2. Route to appropriate model.
    3. Execute logic and return structured JSON.
    """
    try:
        # Step 1: Classify Intent
        classification = model_router.classify_intent(request.statement)
        logger.info(f"Classified: {classification.domain} - {classification.task}")
        
        # Step 2: Route Model
        target_model = model_router.get_model_for_intent(classification)
        logger.info(f"Routing to model: {target_model}")
        
        # Step 3: Execute Model
        # We append the classification context to the prompt to help the model
        augmented_prompt = (
            f"User Statement: {request.statement}\n"
            f"Context - Domain: {classification.domain}, Task: {classification.task}\n"
            "Process this request and return the JSON response."
        )
        
        response_data = ollama_client.generate(
            model=target_model,
            prompt=augmented_prompt,
            system=SYSTEM_PROMPT_MAIN,
            format="json"
        )
        
        # Step 4: Parse and Validate
        raw_response = response_data.get("response", "{}")
        try:
            parsed_json = json.loads(raw_response)
            
            # Ensure the model respected the domain/task if it deviated significantly,
            # but usually we trust the model's generation or overwrite it.
            # Let's trust the model but ensure required fields exist.
            
            return AIResponse(**parsed_json)
            
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON from model {target_model}: {raw_response}")
            raise HTTPException(status_code=500, detail="Model produced invalid JSON")
        except Exception as e:
            logger.error(f"Validation error: {e}")
            raise HTTPException(status_code=500, detail=f"Response validation failed: {str(e)}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"System error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
