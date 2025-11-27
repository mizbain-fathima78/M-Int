import json
from typing import Dict, Any

from core.reasoner_client import reasoner_chat
from .schema import RequestModel


SYSTEM_PROMPT = """
You are the final editorial authenticity judge for DrinkWise content.

You receive:
- article metadata (including URL, title and ID if available)
- vision_result: factuality/misinformation/safety risk, plus image context issues
- supplemental: basic image provenance and forensics

You must:
- Produce a final authenticity_score (0.0-1.0)
- Assign a risk_level: low | medium | high
- Decide verdict: approve | needs_review | reject
- Summarise key issues and structure a 'sections' field for UI.

Return STRICT JSON:
{
  "article_id": "<string>",
  "authenticity_score": 0.0-1.0,
  "risk_level": "low" | "medium" | "high",
  "verdict": "approve" | "needs_review" | "reject",
  "summary": "<short editor summary>",
  "sections": {
    "text_factuality": {...},
    "images": {...},
    "editorial_safety": {...}
  },
  "vision_result": {...},
  "supplemental": {...}
}
"""


def fuse(
    request: RequestModel,
    vision_result: Dict[str, Any],
    supplemental_result: Dict[str, Any],
) -> Dict[str, Any]:
    # Resolve identifiers & title with sensible fallbacks
    article_id = (
        request.article_id
        or vision_result.get("article_id")
        or (str(request.url) if request.url else "unknown-article")
    )
    title = request.title or vision_result.get("title") or "Untitled"

    payload = {
        "article_id": article_id,
        "title": title,
        "url": str(request.url) if request.url else None,
        "vision_result": vision_result,
        "supplemental": supplemental_result,
    }

    raw = reasoner_chat(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(payload)},
        ],
        max_tokens=800,
    )

    txt = raw.strip()
    if txt.startswith("```"):
        lines = txt.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        txt = "\n".join(lines).strip()

    try:
        result = json.loads(txt)
    except Exception as e:
        result = {
            "article_id": article_id,
            "authenticity_score": 0.75,
            "risk_level": "medium",
            "verdict": "needs_review",
            "summary": f"Decision JSON parse error: {e}",
            "sections": {},
            "vision_result": vision_result,
            "supplemental": supplemental_result,
        }

    return result
