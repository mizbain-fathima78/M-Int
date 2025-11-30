from openai import OpenAI
import hashlib
import json
from typing import Dict, Any
from pydantic import BaseModel

def to_python(x):
    """Recursively convert ANYTHING (Pydantic models, HttpUrl, etc.) into pure dict/list."""
    if isinstance(x, BaseModel):
        return x.model_dump()
    elif isinstance(x, dict):
        return {k: to_python(v) for k, v in x.items()}
    elif isinstance(x, list):
        return [to_python(i) for i in x]
    else:
        # For primitives (including HttpUrl → str)
        return str(x)


client = OpenAI()


SYSTEM_PROMPT = """
You are MyMMIC — a safety + authenticity engine for public health content.

Evaluate:
- misinformation risk
- content authenticity
- image manipulation / AI usage
- safety violations
- consistency between text and images
- public health trustworthiness

Return STRICT JSON:
{
 "authenticity_score": 0.0-1.0,
 "misinformation_risk": 0.0-1.0,
 "verdict": "genuine | suspicious | misleading | unknown",
 "reasons": ["..."],
 "recommended_actions": ["..."]
}
"""


def accumulate_usage(usage_dict, resp):
    if hasattr(resp, "usage") and resp.usage:
        usage_dict["prompt_tokens"] += getattr(resp.usage, "prompt_tokens", 0)
        usage_dict["completion_tokens"] += getattr(resp.usage, "completion_tokens", 0)
        usage_dict["total_tokens"] += getattr(resp.usage, "total_tokens", 0)

    try:
        if hasattr(resp, "response"):
            u = resp.response.get("metadata", {}).get("usage", {})
            usage_dict["prompt_tokens"] += u.get("prompt_tokens", 0)
            usage_dict["completion_tokens"] += u.get("completion_tokens", 0)
            usage_dict["total_tokens"] += u.get("total_tokens", 0)
    except:
        pass


def fuse(request, vision_result, supplemental_result) -> Dict[str, Any]:
    dec_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    print(vision_result)

    llm_input = {
        "url": request.url,
        "summary": vision_result["summary"],
        "metadata": vision_result["metadata"],
        "images": vision_result["images"],
        "supplemental": supplemental_result,
    }

    safe_llm_input = to_python(llm_input)

    resp = client.chat.completions.create(
        model="gpt-4.1",
        temperature=0,
        max_tokens=450,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(safe_llm_input)
},
        ],
    )

    accumulate_usage(dec_usage, resp)

    try:
        parsed = json.loads(resp.choices[0].message.content)
    except:
        parsed = {
            "authenticity_score": 0.5,
            "misinformation_risk": 0.5,
            "verdict": "unknown",
            "reasons": ["LLM returned invalid JSON"],
            "recommended_actions": []
        }

    listing_id = hashlib.sha256(str(request.url).encode()).hexdigest()[:12]

    return {
        "listing_id": listing_id,
        "authenticity_score": parsed["authenticity_score"],
        "ai_likelihood": max([i["ai_likelihood"] for i in vision_result["images"]] or [0]),
        "manipulation_likelihood": max([i["manipulation_likelihood"] for i in vision_result["images"]] or [0]),
        "fraud_score": parsed["misinformation_risk"],
        "verdict": parsed["verdict"],
        "reasons": parsed["reasons"],
        "recommended_actions": parsed["recommended_actions"],
        "vision_result": vision_result,
        "supplemental": supplemental_result,
        "_usage": dec_usage,
    }
