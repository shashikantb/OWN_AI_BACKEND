from typing import List, Optional, Any
from pydantic import BaseModel, Field

class AIRequest(BaseModel):
    statement: str = Field(..., description="The natural language instruction for the AI")

class AIResponse(BaseModel):
    domain: str = Field(..., description="The classified domain of the request (coding, gym_fitness, general_ai)")
    task: str = Field(..., description="The specific task type identified")
    intent_summary: str = Field(..., description="Brief summary of what the user wants")
    confidence: float = Field(..., description="Confidence score between 0 and 1")
    action_plan: List[str] = Field(..., description="Steps taken or to be taken")
    output: Any = Field(..., description="The actual result/response content")
    warnings: List[str] = Field(default_factory=list, description="Any warnings or notes during execution")

class ModelClassification(BaseModel):
    domain: str
    task: str
