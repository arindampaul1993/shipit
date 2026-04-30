import re
from .rubric import RUBRIC


def detect_patterns(code, category):
    category_def = RUBRIC.get(category, {})
    results = []
    for pattern in category_def.get("patterns", []):
        found = False
        for signal in pattern["signals"]:
            if re.search(signal, code, re.IGNORECASE | re.MULTILINE):
                found = True
                break
        results.append({
            "pattern": pattern["name"],
            "weight": pattern["weight"],
            "detected": found,
        })
    return results


def static_score(code):
    scores = {}
    all_findings = {}
    for category in RUBRIC:
        results = detect_patterns(code, category)
        total_weight = sum(r["weight"] for r in results)
        earned = sum(r["weight"] for r in results if r["detected"])
        score = round(earned / total_weight * 100) if total_weight > 0 else 0
        scores[category] = score
        all_findings[category] = results
    overall = round(sum(scores.values()) / len(scores)) if scores else 0
    return {"scores": scores, "findings": all_findings, "overall": overall}
