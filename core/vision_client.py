from typing import List, Dict, Any, Tuple
from openai import OpenAI
from .config import OPENAI_API_KEY, VISION_MODEL
import base64

client = OpenAI(api_key=OPENAI_API_KEY)


# -----------------------------------------------
# Helper: Convert file → base64
# -----------------------------------------------
def to_base64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


# -----------------------------------------------
# Main Vision Chat
# Accepts:
# messages = [
#   {"role": "system", "content": [{"type": "text", "text": "..."}]},
#   {"role": "user", "content": [
#       {"type": "text", "text": "..."},
#       {"type": "image_url", "image_url": {"url": "data:image/..."}}
#   ]}
# ]
# -----------------------------------------------
def vision_chat(messages: List[Dict[str, Any]]) -> Tuple[str, Dict[str, int]]:
    """
    Wrapper around OpenAI GPT-4.1 vision.
    Returns (assistant_text, usage_metrics)
    """

    # Validate content types
    for msg in messages:
        for part in msg["content"]:
            if part["type"] not in ("text", "image_url"):
                raise ValueError(f"Unsupported content type: {part}")

    resp = client.chat.completions.create(
        model=VISION_MODEL,
        messages=messages,
        max_completion_tokens=8000,
        temperature=0.1,
    )

    # Extract assistant message
    text = resp.choices[0].message.content

    # Extract token usage
    usage = {
        "input_tokens": resp.usage.prompt_tokens if hasattr(resp, "usage") else 0,
        "output_tokens": resp.usage.completion_tokens if hasattr(resp, "usage") else 0,
        "total_tokens": resp.usage.total_tokens if hasattr(resp, "usage") else 0,
    }

    return text, usage
