from pydantic import BaseModel, Field
from typing import Dict, Any, List

class SearchQuery(BaseModel):
    query: str = Field(..., description="The natural language string or symptoms from the chatbot.")
    top_k: int = Field(5, description="Number of results to return.")

class SearchResult(BaseModel):
    technique: Dict[str, Any]
    similarity_score: float = Field(..., description="Cosine similarity score (0 to 1). 1 is exact match.")
