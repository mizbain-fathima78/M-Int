from typing import Dict, Any
import requests
from PIL import Image, ImageChops
import numpy as np
import io


def load_image(url: str):
    try:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        return Image.open(io.BytesIO(resp.content)).convert("RGB")
    except:
        return None


def ela(img: Image.Image) -> float:
    try:
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=90)
        buf.seek(0)
        resaved = Image.open(buf)
        diff = ImageChops.difference(img, resaved)
        extrema = diff.getextrema()
        err = sum([e[1] for e in extrema])
        return min(err / (255 * 3), 1.0)
    except:
        return 0.0


def noise(img: Image.Image) -> float:
    arr = np.array(img.convert("L"))
    var = float(np.var(arr - np.mean(arr)))
    return min(var / 5000.0, 1.0)


def exif(img: Image.Image):
    try:
        data = img._getexif()
        return {k: str(v) for k, v in data.items()} if data else {}
    except:
        return {}


def run(request, vision_result) -> Dict[str, Any]:
    per_image = []

    for img in vision_result["images"]:
        url = img["image_url"]
        pil = load_image(url)

        if pil is None:
            per_image.append({"image_url": url, "ela": None, "noise": None, "exif": None})
            continue

        per_image.append({
            "image_url": url,
            "ela": ela(pil),
            "noise": noise(pil),
            "exif": exif(pil),
        })

    return {"per_image": per_image}
