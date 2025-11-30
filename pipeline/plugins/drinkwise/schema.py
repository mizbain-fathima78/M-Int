from pydantic import BaseModel, HttpUrl
from typing import Any, Dict, List


class RequestModel(BaseModel):
    url: HttpUrl


class ResponseModel(BaseModel):
    listing_id: str
    authenticity_score: float
    ai_likelihood: float
    manipulation_likelihood: float
    fraud_score: float
    verdict: str
    reasons: List[str]
    recommended_actions: List[str]
    vision_result: Dict[str, Any]
    supplemental: Dict[str, Any]
