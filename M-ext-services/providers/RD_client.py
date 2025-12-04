import asyncio
import os
from realitydefender import RealityDefender
from dotenv import load_dotenv
import traceback

load_dotenv()

API_KEY = os.getenv("RD_API_KEY")
client = RealityDefender(api_key=API_KEY)

# IMPORTANT: SDK is NOT thread-safe
_sdk_lock = asyncio.Lock()

# ---------- SINGLE IMAGE ----------
async def detect_single(image_path: str):
    try:
        async with _sdk_lock:
            return await asyncio.to_thread(client.detect_file, image_path)

    except Exception as e:
        return {
            "provider": "reality_defender",
            "error_type": type(e).__name__,
            "message": str(e),
            "trace": traceback.format_exc()
        }

# ---------- BATCH ----------
async def detect_batch(image_paths: list[str]):
    results = []
    for img in image_paths:
        results.append(await detect_single(img))
    return results

# ---------- CLEANUP ----------
async def cleanup():
    await asyncio.to_thread(client.cleanup_sync)
