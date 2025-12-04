import aiohttp, os, traceback
from dotenv import load_dotenv

load_dotenv()

USER = os.getenv("SE_USER")
SECRET = os.getenv("SE_SECRET")

if not USER or not SECRET:
    raise RuntimeError("Sightengine API credentials missing")

ENDPOINT = "https://api.sightengine.com/1.0/check.json"
MODELS = "genai"

# ---------- SINGLE ----------
async def detect_single(image_path):
    try:
        async with aiohttp.ClientSession() as s:
            with open(image_path, "rb") as f:
                data = aiohttp.FormData()
                data.add_field("media", f, filename=image_path)
                data.add_field("models", MODELS)
                data.add_field("api_user", USER)
                data.add_field("api_secret", SECRET)

                async with s.post(ENDPOINT, data=data) as r:
                    raw = await r.text()

                    try:
                        result = await r.json()
                    except:
                        result = raw

                    if r.status != 200:
                        return {
                            "provider": "sightengine",
                            "error_type": "HTTP_ERROR",
                            "status": r.status,
                            "raw": result
                        }

                    return result

    except aiohttp.ClientConnectionError as e:
        return {"provider": "sightengine", "error_type": "NETWORK_ERROR", "message": str(e)}

    except Exception as e:
        return {
            "provider": "sightengine",
            "error_type": type(e).__name__,
            "message": str(e),
            "trace": traceback.format_exc()
        }

# ---------- BATCH ----------
async def detect_batch(image_paths):
    return [await detect_single(img) for img in image_paths]
