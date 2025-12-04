import aiohttp, base64, os, traceback
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("HIVE_API_KEY")

if not API_KEY:
    raise RuntimeError("HIVE_API_KEY missing")

ENDPOINT = "https://api.thehive.ai/api/v3/task/sync"

HEADERS = {
    "Authorization": f"Token {API_KEY}",
    "Content-Type": "application/json"
}

def _encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# ---------- SINGLE ----------
async def detect_single(image_path):
    try:
        payload = {
            "type": "image",
            "content": _encode_image(image_path)
        }

        async with aiohttp.ClientSession() as s:
            async with s.post(ENDPOINT, json=payload, headers=HEADERS) as r:
                raw = await r.text()

                if r.status != 200:
                    return {
                        "provider": "hive",
                        "error_type": "HTTP_ERROR",
                        "status": r.status,
                        "raw": raw
                    }

                return await r.json()

    except aiohttp.ClientConnectionError as e:
        return {"provider": "hive", "error_type": "NETWORK_ERROR", "message": str(e)}

    except Exception as e:
        return {
            "provider": "hive",
            "error_type": type(e).__name__,
            "message": str(e),
            "trace": traceback.format_exc()
        }

# ---------- BATCH ----------
async def detect_batch(image_paths):
    return [await detect_single(img) for img in image_paths]
