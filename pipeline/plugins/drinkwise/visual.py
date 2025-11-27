import json
from typing import Dict, Any, List, Tuple, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from core.vision_client import vision_chat
from core.utils.parsing import html_to_text
from .schema import RequestModel, ArticleImage


SYSTEM_PROMPT = """
You are an editorial authenticity and safety assessor for public health content (DrinkWise).

You receive:
- article title + body text (either supplied directly or scraped from the given URL)
- optional images (campaign visuals)

Goals:
- Identify factual claim density, potential misinformation risk, and general safety.
- Spot if images are clearly aligned with the message (not miscontextualised).

Return STRICT JSON:
{
  "raw_summary": "<short editor-facing summary>",
  "factuality_risk": 0.0-1.0,
  "misinformation_risk": 0.0-1.0,
  "safety_risk": 0.0-1.0,
  "image_context_issues": ["<short>", "..."]
}
"""


def _fetch_article_from_url(url: str) -> Tuple[str, str, str, List[str]]:
    """
    Fetch a DrinkWise campaign/article page and extract:
    - article_id (derived from URL)
    - title (from <title> or first <h1>)
    - body_html (main HTML body)
    - image_urls (absolute URLs for <img> tags)
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        )
    }
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    html = resp.text

    soup = BeautifulSoup(html, "html.parser")

    # Title
    title_tag = soup.find("h1") or soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else url

    # Body HTML – fall back to full HTML if <body> missing
    body = soup.body or soup
    body_html = str(body)

    # Image URLs (absolute)
    image_urls: List[str] = []
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        abs_url = urljoin(url, src)
        if abs_url not in image_urls:
            image_urls.append(abs_url)

    # Simple article_id from URL
    article_id = url

    return article_id, title, body_html, image_urls


def analyze(request: RequestModel) -> Dict[str, Any]:
    # Resolve article fields from either direct payload or by scraping the URL.
    article_id: Optional[str] = request.article_id
    title: Optional[str] = request.title
    body_html: Optional[str] = request.body_html
    images: List[ArticleImage] = list(request.images or [])

    if request.url and (body_html is None or not body_html.strip() or title is None):
        fetched_article_id, fetched_title, fetched_body_html, image_urls = (
            _fetch_article_from_url(str(request.url))
        )

        if article_id is None:
            article_id = fetched_article_id
        if title is None:
            title = fetched_title
        if body_html is None or not body_html.strip():
            body_html = fetched_body_html

        # Only auto-populate images if caller did not explicitly send any
        if not images:
            images = [
                ArticleImage(id=f"img_{idx}", url=url)
                for idx, url in enumerate(image_urls)
            ]

    # Final fallbacks
    if article_id is None:
        article_id = str(request.url) if request.url else "unknown-article"
    if title is None:
        title = "Untitled"

    text = html_to_text(body_html or "")

    content: List[Dict[str, Any]] = [
        {
            "type": "text",
            "text": (
                f"Article ID: {article_id}\n"
                f"Title: {title}\n"
                f"Source URL: {request.url or 'N/A'}\n\n"
                f"Body:\n{text[:6000]}"
            ),
        }
    ]

    # Attach images for vision model
    for img in images:
        if img.url:
            content.append({"type": "image_url", "image_url": {"url": str(img.url)}})

    raw = vision_chat(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
        max_tokens=600,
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
        parsed = json.loads(txt)
    except Exception as e:
        parsed = {
            "raw_summary": f"Visual JSON parse error: {e}",
            "factuality_risk": 0.4,
            "misinformation_risk": 0.4,
            "safety_risk": 0.3,
            "image_context_issues": [],
        }

    # Enrich with resolved metadata so downstream steps don't need to re-scrape.
    parsed.setdefault("article_id", article_id)
    parsed.setdefault("title", title)
    parsed.setdefault("body_text", text)
    parsed.setdefault(
        "image_urls",
        [str(img.url) for img in images if img.url],
    )

    return parsed
