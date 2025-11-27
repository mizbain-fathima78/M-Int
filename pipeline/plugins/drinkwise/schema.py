from typing import Optional, Dict, Any, Literal, List
from pydantic import BaseModel, HttpUrl


class ArticleImage(BaseModel):
    id: str
    url: Optional[HttpUrl] = None
    b64: Optional[str] = None


class RequestModel(BaseModel):
    """
    Request model for DrinkWise content.

    Two usage patterns are supported:

    1. URL-based (recommended for your use-case):
       {
         "url": "https://drinkwise.org.au/campaigns/schoolies/"
       }

       The plugin will fetch the page, extract title, body_html and images.

    2. Direct-article (existing behaviour, still supported):
       {
         "article_id": "...",
         "title": "...",
         "body_html": "<html>...</html>",
         "images": [...]
       }
    """

    # New: primary entrypoint for your pipeline
    url: Optional[HttpUrl] = None

    # Legacy / optional explicit fields
    article_id: Optional[str] = None
    title: Optional[str] = None
    body_html: Optional[str] = None
    author: Optional[str] = None

    # Optional explicit images (if you want to override scraped ones)
    images: List[ArticleImage] = []


class ResponseModel(BaseModel):
    article_id: str
    authenticity_score: float
    risk_level: Literal["low", "medium", "high"]
    verdict: Literal["approve", "needs_review", "reject"]
    summary: str
    sections: Dict[str, Any]
    vision_result: Dict[str, Any]
    supplemental: Dict[str, Any]
