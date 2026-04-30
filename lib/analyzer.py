import os
import sys
import json
import time
import uuid
import urllib.request
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from .patterns import static_score, detect_patterns
from .rubric import RUBRIC, get_grade
from .rag.search import search_patterns
from .resilience import call_with_retry, circuit_breaker
from .cache import response_cache
from .budget import budget
from .logging import log_event
from .metrics_store import metrics

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

ANALYSIS_PROMPT = """You are a production readiness auditor for LLM integrations. Analyze the following {language} code and score it.

## Code to analyze:
```{language}
{code}
```

## Reference patterns (best practices relevant to this code):
{rag_context}

## Scoring categories:
- resilience: retry logic, backoff, circuit breaker, graceful degradation, timeouts
- safety: input sanitization, output validation, hallucination checks, content filtering, PII handling
- observability: structured logging, token tracking, latency measurement, request logging, error categorization
- cost_control: budget limits, caching, model routing, loop detection, max_tokens config

## Instructions:
For each category, score 0-100 based on what patterns ARE and ARE NOT present.
For each missing pattern, provide a specific fix suggestion.

Return ONLY valid JSON matching this schema:
{{
  "categories": {{
    "resilience": {{
      "score": <int 0-100>,
      "findings": [
        {{"pattern": "<name>", "status": "present"|"missing", "message": "<explanation>", "suggestion": "<fix or null>"}}
      ]
    }},
    "safety": {{ ... same structure ... }},
    "observability": {{ ... same structure ... }},
    "cost_control": {{ ... same structure ... }}
  }}
}}"""


def _build_rag_context(code):
    patterns = search_patterns(code, top_k=4)
    lines = []
    for p in patterns:
        lines.append(f"**{p['pattern_name']}** ({p['category']}): {p['description']}")
        lines.append(f"  Why: {p['why_it_matters']}")
        lines.append(f"  Good: {p['good_example'][:150]}...")
        lines.append("")
    return "\n".join(lines)


def _call_gemini(prompt):
    def _do_call():
        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY not set")
        url = f"{GEMINI_URL}?key={api_key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 2048, "temperature": 0.1}
        }).encode()
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read())
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        token_count = data.get("usageMetadata", {})
        input_tokens = token_count.get("promptTokenCount", len(prompt) // 4)
        output_tokens = token_count.get("candidatesTokenCount", len(text) // 4)
        return {"text": text, "input_tokens": input_tokens, "output_tokens": output_tokens}
    return call_with_retry(_do_call, max_retries=2, base_delay=1.0)


def _parse_llm_response(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def analyze(code, language="python"):
    request_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()

    log_event("scan_started", request_id=request_id, code_length=len(code), language=language)

    cached = response_cache.get(code)
    if cached:
        latency_ms = (time.perf_counter() - start) * 1000
        metrics.record_latency(latency_ms)
        log_event("scan_complete", request_id=request_id, cached=True, latency_ms=round(latency_ms))
        return {**cached, "request_id": request_id, "cached": True, "analysis_time_ms": round(latency_ms)}

    static = static_score(code)

    estimated_tokens = len(code) // 4 + 1500
    can_call, reason = budget.check(estimated_tokens)

    llm_result = None
    if can_call and circuit_breaker.can_call():
        rag_context = _build_rag_context(code)
        prompt = ANALYSIS_PROMPT.format(language=language, code=code[:6000], rag_context=rag_context)
        response = _call_gemini(prompt)
        if response:
            total_tokens = response["input_tokens"] + response["output_tokens"]
            budget.record(total_tokens)
            metrics.record_tokens(total_tokens)
            llm_result = _parse_llm_response(response["text"])

    result = _merge_results(static, llm_result)
    latency_ms = (time.perf_counter() - start) * 1000
    metrics.record_latency(latency_ms)
    metrics.record_scan(result)

    result["request_id"] = request_id
    result["cached"] = False
    result["analysis_time_ms"] = round(latency_ms)
    result["tokens_used"] = budget.used_today
    result["degraded"] = llm_result is None

    response_cache.set(code, result)
    log_event("scan_complete", request_id=request_id, cached=False,
              latency_ms=round(latency_ms), overall_score=result.get("overall_score"))

    return result


def _merge_results(static, llm_result):
    categories = {}
    for cat in RUBRIC:
        static_findings = static["findings"][cat]
        static_cat_score = static["scores"][cat]

        if llm_result and cat in llm_result.get("categories", {}):
            llm_cat = llm_result["categories"][cat]
            llm_score = llm_cat.get("score", static_cat_score)
            merged_score = round(static_cat_score * 0.4 + llm_score * 0.6)
            findings = llm_cat.get("findings", [])
        else:
            merged_score = static_cat_score
            findings = []
            for sf in static_findings:
                findings.append({
                    "pattern": sf["pattern"],
                    "status": "present" if sf["detected"] else "missing",
                    "message": f"{'Detected' if sf['detected'] else 'Not detected'} via static analysis.",
                    "suggestion": None if sf["detected"] else f"Consider adding {sf['pattern'].replace('_', ' ')}.",
                })

        categories[cat] = {"score": merged_score, "findings": findings}

    overall = round(sum(c["score"] for c in categories.values()) / len(categories))
    grade_letter, grade_label = get_grade(overall)

    return {
        "overall_score": overall,
        "overall_grade": grade_label,
        "grade_letter": grade_letter,
        "categories": categories,
    }
