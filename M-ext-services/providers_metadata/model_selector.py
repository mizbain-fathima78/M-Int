from providers_metadata.model_registry import PROVIDERS_META, WEIGHTS

def score_provider(name):
    metrics = PROVIDERS_META[name]
    return sum(metrics[m] * WEIGHTS[m] for m in WEIGHTS)

def get_best_provider():
    return max(PROVIDERS_META, key=score_provider)
