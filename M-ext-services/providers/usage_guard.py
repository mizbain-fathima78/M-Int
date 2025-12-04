from collections import defaultdict

# Each provider allowed 2 max calls
MAX_CALLS_PER_PROVIDER = 2

# Track counts
provider_calls = defaultdict(int)

# Track (provider, image_path) pairs
used_pairs = set()

def allow_call(provider, image_path):
    key = (provider, image_path)

    if key in used_pairs:
        return False, "Duplicate image-provider call blocked"

    if provider_calls[provider] >= MAX_CALLS_PER_PROVIDER:
        return False, f"Provider '{provider}' exceeded allowed limit"

    used_pairs.add(key)
    provider_calls[provider] += 1
    return True, None
