from .RD_client import detect_single as rd_single, detect_batch as rd_batch
from .Hive_client import detect_single as hive_single, detect_batch as hive_batch
from .AI_or_not_client import detect_single as aionot_single, detect_batch as aionot_batch
from .sightengine_client import detect_single as se_single, detect_batch as se_batch
from .sensity_client import detect_single as sensity_single, detect_batch as sensity_batch

from providers_metadata.model_selector import get_best_provider
from providers.result_formatter import format_result
from providers.usage_guard import allow_call

PROVIDERS = {
    "rd":       {"single": rd_single,       "batch": rd_batch},
    "hive":     {"single": hive_single,     "batch": hive_batch},
    "aiornot":  {"single": aionot_single,   "batch": aionot_batch},
    "sightengine": {"single": se_single,    "batch": se_batch},
    "sensity":  {"single": sensity_single,  "batch": sensity_batch},
}

async def detect(provider: str, image_path: str):
    provider = provider or get_best_provider()

    allowed, reason = allow_call(provider, image_path)
    if not allowed:
        return {
            "provider": provider,
            "warning": reason
        }

    return await PROVIDERS[provider]["single"](image_path)


async def detect_batch(image_paths: list[str]):
    provider = get_best_provider()   # ✅ Auto-select provider for batch
    results = []

    for img in image_paths:
        allowed, reason = allow_call(provider, img)

        if not allowed:
            results.append({
                "provider": provider,
                "warning": reason
            })
            continue

        try:
            results.append(
                await PROVIDERS[provider]["single"](img)
            )
        except Exception as e:
            results.append({
                "provider": provider,
                "error": str(e)
            })

    return {
        "provider_used": provider,
        "results": results
    }

# ----------- RUN ALL PROVIDERS -----------
async def detect_all(image_path):
    results = {}

    for name, funcs in PROVIDERS.items():
        allowed, reason = allow_call(name, image_path)

        if not allowed:
            results[name] = {"provider": name, "warning": reason}
            continue

        results[name] = await funcs["single"](image_path)

    return results

