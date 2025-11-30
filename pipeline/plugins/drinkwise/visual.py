import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from openai import OpenAI
import hashlib
import base64
from typing import Dict, Any, List
import json

client = OpenAI()

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# ---------------------------
# TOKEN USAGE ACCUMULATOR
# ---------------------------
def accumulate_usage(usage_dict, resp):
    """
    Supports:
      - Chat Completions API: resp.usage
      - Responses API: resp.response["metadata"]["usage"]
    """
    if not resp:
        return

    # Chat Completions API
    if hasattr(resp, "usage") and resp.usage:
        usage_dict["prompt_tokens"] += getattr(resp.usage, "prompt_tokens", 0)
        usage_dict["completion_tokens"] += getattr(resp.usage, "completion_tokens", 0)
        usage_dict["total_tokens"] += getattr(resp.usage, "total_tokens", 0)

    # New Responses API
    try:
        if hasattr(resp, "response"):
            meta = resp.response.get("metadata", {})
            usage = meta.get("usage", {})
            usage_dict["prompt_tokens"] += usage.get("prompt_tokens", 0)
            usage_dict["completion_tokens"] += usage.get("completion_tokens", 0)
            usage_dict["total_tokens"] += usage.get("total_tokens", 0)
    except:
        pass


# ---------------------------
# SCRAPER
# ---------------------------
def scrape_page(url: str) -> Dict[str, Any]:
    resp = requests.get(url, headers=BROWSER_HEADERS, timeout=20)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    root = soup.find("main") or soup.body

    paragraphs = []
    for p in root.find_all("p"):
        text = p.get_text(strip=True)
        if len(text) > 20:
            paragraphs.append(text)

    images = []

    for img in root.find_all("img"):

        # Try multiple common image attributes
        candidates = [
            img.get("src"),
            img.get("data-src"),
            img.get("data-lazy"),
            img.get("data-original"),
            img.get("data-img"),
            img.get("data-image"),
        ]

        # If srcset exists, extract the FIRST url before whitespace/comma
        srcset = img.get("srcset")
        if srcset:
            first_src = srcset.split(",")[0].strip().split(" ")[0]
            candidates.append(first_src)

        # Normalize: remove None, non-str, empty, lists, invalid
        clean_candidates = []

        for c in candidates:
            if not c:
                continue

            # If list → take first element
            if isinstance(c, list) and len(c) > 0:
                c = c[0]

            # Now ensure string
            if not isinstance(c, str):
                continue

            # Skip base64 inline images
            if c.startswith("data:"):
                continue

            # Skip empty strings or '#'
            if c in ["", "#"]:
                continue

            clean_candidates.append(c)

        # If nothing usable → continue
        if not clean_candidates:
            continue

        # Use the first valid one
        final_src = clean_candidates[0]

        # FINAL SAFETY: force cast to str
        try:
            final_src = str(final_src)
        except Exception:
            continue

        # Skip garbage strings
        if final_src.strip() == "" or final_src.strip() == "None":
            continue

        # Skip dict-like or object-like remnants
        if final_src.startswith("{") or final_src.startswith("[") or "object" in final_src:
            continue

        # Finally safe to join
        try:
            images.append(urljoin(url, final_src))
        except Exception:
            # If still fails, skip the image
            continue

    metadata = {
        "title": soup.title.text.strip() if soup.title else "",
        "canonical": (soup.find("link", rel="canonical") or {}).get("href"),
        "description": (soup.find("meta", attrs={"name": "description"}) or {}).get("content"),
    }

    return {
        "paragraphs": paragraphs,
        "images": images,
        "metadata": metadata
    }


# ---------------------------
# SUMMARIZER (LLM)
# ---------------------------
def summarize_text(paragraphs: List[str], usage) -> str:
    joined = " ".join(paragraphs)[:5000]

    resp = client.chat.completions.create(
        model="gpt-4.1",
        temperature=0,
        max_tokens=300,
        messages=[
            {"role": "system", "content": "Summarize webpage content for authenticity + safety analysis."},
            {"role": "user", "content": joined},
        ],
    )

    accumulate_usage(usage, resp)
    return resp.choices[0].message.content


# ---------------------------
# IMAGE ANALYSIS (HYBRID)
# ---------------------------
def analyze_image(img_url: str, context: str, usage) -> Dict[str, Any]:
    # Pass 1: URL only
    url_pass = client.responses.create(
        model="gpt-4.1",
        max_output_tokens=300,
        input=[
            {"role": "system", "content": "Analyze image for AI generation, manipulation, safety."},
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": context},
                    {"type": "input_image", "image_url": img_url},
                ],
            },
        ],
    )
    accumulate_usage(usage, url_pass)

    try:
        parsed = json.loads(url_pass.output_text)
    except:
        parsed = {"ai_generated_likelihood": 0, "manipulation_likelihood": 0, "verdict": "unknown"}

    # Suspicious? → Deep pass
    suspicious = (
        parsed.get("ai_generated_likelihood", 0) > 0.45
        or parsed.get("manipulation_likelihood", 0) > 0.35
        or parsed.get("verdict") in ["suspicious", "unsafe", "likely_ai_generated"]
    )

    if suspicious:
        raw = requests.get(img_url, timeout=20).content
        b64 = base64.b64encode(raw).decode()

        deep = client.responses.create(
            model="gpt-4.1",
            max_output_tokens=400,
            input=[
                {"role": "system", "content": "Deep forensic analysis."},
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": context},
                        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{b64}"},
                    ],
                },
            ],
        )

        accumulate_usage(usage, deep)

        try:
            parsed = json.loads(deep.output_text)
        except:
            pass

    return {
        "image_url": img_url,
        "ai_likelihood": parsed.get("ai_generated_likelihood", 0),
        "manipulation_likelihood": parsed.get("manipulation_likelihood", 0),
        "safety_violations": parsed.get("safety_violations", []),
        "verdict": parsed.get("verdict", "unknown"),
        "raw": parsed,
    }


# ---------------------------
# VISUAL ENTRYPOINT
# ---------------------------
def analyze(request) -> Dict[str, Any]:
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    page = scrape_page(request.url)

    summary = ""
    if page["paragraphs"]:
        summary = summarize_text(page["paragraphs"], usage)

    per_image = []
    for img in page["images"]:
        per_image.append(
            analyze_image(img, summary[:300] if summary else "", usage)
        )

    return {
        "summary": summary,
        "images": per_image,
        "metadata": page["metadata"],
        "_usage": usage,
    }
