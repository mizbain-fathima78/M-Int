def format_result(provider, result):
    # -------- ERROR CASE ----------
    if isinstance(result, dict) and "error_type" in result:
        return [
            f"{provider.upper()}: ERROR",
            f"Type: {result['error_type']}",
            f"Message: {result.get('message') or result.get('raw', '')[:80]}"
        ]

    # -------- REALITY DEFENDER ----------
    if provider == "rd":
        return [
            "REALITY DEFENDER:",
            f"Verdict: {result['status']}",
            f"Score: {round(result['score'], 2)}"
        ]

    # -------- AI OR NOT ----------
    if provider == "aiornot":
        report = result.get("report", {})
        ai = report.get("ai_generated", {}).get("ai", {})
        verdict = report.get("ai_generated", {}).get("verdict", "UNKNOWN")

        return [
            "AI OR NOT:",
            f"Verdict: {verdict.upper()}",
            f"Confidence: {round(ai.get('confidence', 0) * 100, 2)}%"
        ]

    # -------- SIGHTENGINE ----------
    if provider == "sightengine":
        score = result.get("type", {}).get("ai_generated", "N/A")

        return [
            "SIGHTENGINE:",
            f"AI Score: {round(float(score), 2)}",
            "Status: OK"
        ]

    # -------- HIVE ----------
    if provider == "hive":
        return [
            "HIVE:",
            "Status: Response Received",
            "Details: Check dashboard"
        ]

    # -------- SENSITY ----------
    if provider == "sensity":
        return [
            "SENSITY (SIMULATED):",
            "Status: OK",
            f"Deepfake Score: {result['deepfake_score']}"
        ]

    # -------- FALLBACK ----------
    return [
        provider.upper(),
        "Status: Unknown Format",
        "Check raw output"
    ]
