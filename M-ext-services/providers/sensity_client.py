# dummy 

import os
import random

# ---------- SINGLE IMAGE ----------
async def detect_single(image_path):
    try:
        return {
            "provider": "sensity",
            "status": "SIMULATED",
            "file": image_path,
            "deepfake_score": round(random.uniform(0, 0.1), 3)
        }
    except Exception as e:
        return {
            "provider": "sensity",
            "error_type": "SIMULATION_ERROR",
            "message": str(e)
        }

# ---------- BATCH ----------
async def detect_batch(image_paths: list[str]):
    return [await detect_single(i) for i in image_paths]
