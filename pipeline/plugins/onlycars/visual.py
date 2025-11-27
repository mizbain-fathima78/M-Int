import json
from typing import Any, Dict
from openai import OpenAI
from core.vision_client import vision_chat
from .schema import RequestModel
from core.utils.image_loader import ImageInput, to_base64  # keeps your loader intact
import mimetypes

client = OpenAI()


def upload_file_and_get_id(img: ImageInput) -> str:
    """
    Supports BOTH loading from local path or from base64 string.
    Always uploads the file bytes to OpenAI → returns file_id.
    """

    # 1️⃣ Path wins if present
    if img.path:
        with open(img.path, "rb") as f:
            resp = client.files.create(file=f, purpose="vision")
        return resp.id

    # 2️⃣ Otherwise use b64 field (decode it)
    if img.b64:
        import base64, io

        raw_bytes = base64.b64decode(img.b64)
        buffer = io.BytesIO(raw_bytes)
        resp = client.files.create(file=buffer, purpose="vision")
        return resp.id

    raise ValueError(
        f"Image '{img.id}' must contain either 'path' or 'b64'. " "Received neither."
    )


VISION_SYSTEM_PROMPT = """
You are an automotive image forensics and fraud expert.

You receive:
- multiple photos of a car listing
- optional seller notes

Goals:
- Decide if images look real vs AI-generated.
- Detect manipulation (fake plates, weird reflections, inconsistent shadows, missing details).
- Spot cross-image inconsistencies (different cars, colors, environments).

Return STRICT JSON:
{
  "raw_summary": "<short description>",
  "ai_likelihood": 0.0-1.0,
  "manipulation_likelihood": 0.0-1.0,
  "fraud_risk": 0.0-1.0,
  "inconsistencies": ["<issue>", "..."],
  "per_image_notes": {
    "<image_id>": ["<note>", "..."]
  }
}
"""


def analyze(request: RequestModel) -> Dict[str, Any]:

    content = [
        {
            "type": "text",
            "text": (
                f"Listing ID: {request.listing_id}\n"
                f"Seller Notes: {request.seller_notes}"
            ),
        }
    ]

    for img in request.images:

        wrapper = ImageInput(id=img.id, path=img.path, b64=img.b64)
        b64 = to_base64(wrapper)

        mime = "jpeg"
        if img.path:
            mime_guess = mimetypes.guess_type(img.path)[0]
            if mime_guess:
                mime = mime_guess.split("/")[-1]

        data_uri = f"data:image/{mime};base64,{b64}"

        content.append({"type": "image_url", "image_url": {"url": data_uri}})

    raw, usage = vision_chat(
        [
            {
                "role": "system",
                "content": [{"type": "text", "text": VISION_SYSTEM_PROMPT}],
            },
            {"role": "user", "content": content},
        ]
    )

    txt = raw.strip()
    if txt.startswith("```"):
        txt = "\n".join(txt.split("\n")[1:-1])

    try:
        parsed = json.loads(txt)
    except Exception:
        parsed = {
            "raw_summary": "vision parsing failed",
            "ai_likelihood": 0.5,
            "manipulation_likelihood": 0.5,
            "fraud_risk": 0.5,
            "inconsistencies": [],
            "per_image_notes": {img.id: [] for img in request.images},
        }

    # Attach token usage
    parsed["_usage"] = usage

    return parsed
