from typing import List, Dict, Any
from openai import OpenAI
from .config import OPENAI_API_KEY, REASONER_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)


def reasoner_chat(
    messages: List[Dict[str, Any]], max_tokens: int = 8000, 
    temperature: float = 0.1
) -> str:
    """
    Wrapper for text-only fusion / reasoning calls.
    """
    resp = client.chat.completions.create(
        model=REASONER_MODEL,
        messages=messages,
        max_completion_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message.content
