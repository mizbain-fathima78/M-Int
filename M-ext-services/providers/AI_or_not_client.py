import aiohttp
import os
import traceback
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AIONOT_API_KEY")

if not API_KEY:
    raise RuntimeError("AIORNOT_API_KEY not found in .env")

ENDPOINT = "https://api.aiornot.com/v2/image/sync"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

# ---------- SINGLE IMAGE ----------
async def detect_single(image_path: str):
    try:
        async with aiohttp.ClientSession() as s:
            with open(image_path, "rb") as f:
                data = aiohttp.FormData()
                data.add_field("image", f, filename=image_path)

                async with s.post(ENDPOINT, headers=HEADERS, data=data) as r:
                    raw = await r.text()

                    if r.status != 200:
                        return {
                            "provider": "aiornot",
                            "error_type": "HTTP_ERROR",
                            "status": r.status,
                            "raw": raw
                        }

                    return await r.json()

    except aiohttp.ClientConnectionError as e:
        return {"provider": "aiornot", "error_type": "NETWORK_ERROR", "message": str(e)}

    except Exception as e:
        return {
            "provider": "aiornot",
            "error_type": type(e).__name__,
            "message": str(e),
            "trace": traceback.format_exc()
        }

# ---------- BATCH ----------
async def detect_batch(image_paths):
    results = []
    for img in image_paths:
        results.append(await detect_single(img))
    return results
