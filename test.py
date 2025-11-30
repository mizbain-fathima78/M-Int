import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json


def scrape_layout(url: str):
    resp = requests.get(url, headers={
        "User-Agent": "Mozilla/5.0 (MyMMIC Content Analyzer)"
    })
    soup = BeautifulSoup(resp.text, "html.parser")

    data = {
        "url": url,
        "title": soup.title.text.strip() if soup.title else "",
        "sections": [],
        "links": [],
        "metadata": extract_metadata(soup)
    }

    # Extract content from <main> or fallback to <body>
    content_root = soup.find("main") or soup.body

    sections = []
    section_index = 1

    for elem in content_root.find_all(["section", "div", "article"], recursive=True):
        if not elem.get_text(strip=True):
            continue  # skip empty blocks

        block = extract_block(elem, url)
        if block:
            block["id"] = f"section_{section_index}"
            sections.append(block)
            section_index += 1

    data["sections"] = sections

    # Extract all anchors globally
    for a in soup.find_all("a", href=True):
        data["links"].append(urljoin(url, a["href"]))

    return data


def extract_block(elem, base_url):
    block = {
        "type": "content_block",
        "heading": "",
        "paragraphs": [],
        "images": [],
        "image_text_map": []
    }

    # Extract heading in this block
    heading = elem.find(["h1", "h2", "h3"])
    if heading:
        block["heading"] = heading.get_text(strip=True)

    # Extract paragraph content
    for p in elem.find_all("p", recursive=True):
        block["paragraphs"].append(p.get_text(strip=True))

    # Extract images + nearest text
    for img in elem.find_all("img"):
        src = img.get("src")
        if src:
            full_url = urljoin(base_url, src)
            block["images"].append(full_url)

            nearest_text = find_nearest_text(img)
            block["image_text_map"].append({
                "image_url": full_url,
                "nearest_text": nearest_text
            })

    # Skip blocks that are empty
    if not block["paragraphs"] and not block["images"]:
        return None

    return block


def find_nearest_text(img_node):
    """
    Traverse up the DOM tree until a meaningful text is found.
    """

    parent = img_node.parent
    while parent:
        text = parent.get_text(strip=True)
        if text and len(text) > 30:
            return text
        parent = parent.parent

    return ""


def extract_metadata(soup):
    og = {}

    for tag in soup.find_all("meta"):
        prop = tag.get("property", "")
        if prop.startswith("og:"):
            og[prop] = tag.get("content")

    return {
        "canonical": (soup.find("link", rel="canonical") or {}).get("href"),
        "open_graph": og,
        "description": (soup.find("meta", attrs={"name": "description"}) or {}).get("content"),
    }


def export_json(data, filename="drinkwise_schoolies.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"JSON exported to {filename}")


# -------------------
# RUN SCRAPER
# -------------------
if __name__ == "__main__":
    url = "https://drinkwise.org.au/campaigns/schoolies/"
    result = scrape_layout(url)
    export_json(result)
