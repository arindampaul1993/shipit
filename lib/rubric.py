RUBRIC = {
    "resilience": {
        "patterns": [
            {"name": "retry_logic", "weight": 25, "signals": [r"@retry", r"tenacity", r"backoff", r"retry", r"attempt.*except", r"for.*range.*try"]},
            {"name": "exponential_backoff", "weight": 20, "signals": [r"2\s*\*\*\s*attempt", r"wait_exponential", r"exponential", r"backoff\.expo"]},
            {"name": "circuit_breaker", "weight": 20, "signals": [r"circuit.?breaker", r"CircuitBreaker", r"pybreaker", r"OPEN.*CLOSED", r"half.?open", r"failure_threshold"]},
            {"name": "graceful_degradation", "weight": 20, "signals": [r"fallback", r"default_response", r"degraded", r"except.*return"]},
            {"name": "timeout_config", "weight": 15, "signals": [r"timeout\s*=", r"httpx\.Timeout", r"asyncio\.wait_for", r"signal\.alarm"]},
        ]
    },
    "safety": {
        "patterns": [
            {"name": "input_sanitization", "weight": 25, "signals": [r"sanitize", r"injection", r"filter_input", r"blocklist", r"allow.?list", r"validate_input"]},
            {"name": "output_validation", "weight": 25, "signals": [r"pydantic", r"BaseModel", r"json_schema", r"validate", r"model_validate", r"parse_obj"]},
            {"name": "hallucination_checks", "weight": 20, "signals": [r"hallucination", r"fact.?check", r"ground", r"citation", r"verify.*url", r"known_domains"]},
            {"name": "content_filtering", "weight": 15, "signals": [r"content.?filter", r"moderate", r"blocked", r"toxic", r"safety_check"]},
            {"name": "pii_handling", "weight": 15, "signals": [r"pii", r"redact", r"mask", r"anonymize", r"ssn", r"credit.?card"]},
        ]
    },
    "observability": {
        "patterns": [
            {"name": "structured_logging", "weight": 25, "signals": [r"logging", r"structlog", r"loguru", r"logger", r"getLogger", r"log_event"]},
            {"name": "token_tracking", "weight": 25, "signals": [r"\.usage", r"input_tokens", r"output_tokens", r"token_count", r"total_tokens"]},
            {"name": "latency_measurement", "weight": 20, "signals": [r"time\.time\(\)", r"perf_counter", r"latency", r"elapsed", r"duration_ms"]},
            {"name": "request_response_logging", "weight": 15, "signals": [r"log.*request", r"log.*response", r"audit", r"capture", r"record_request"]},
            {"name": "error_categorization", "weight": 15, "signals": [r"RateLimitError", r"APIConnectionError", r"error_type", r"except anthropic"]},
        ]
    },
    "cost_control": {
        "patterns": [
            {"name": "budget_limits", "weight": 25, "signals": [r"budget", r"token.?limit", r"cost.?limit", r"quota", r"max.*budget"]},
            {"name": "response_caching", "weight": 25, "signals": [r"cache", r"lru_cache", r"@cache", r"redis", r"memoize", r"cached"]},
            {"name": "model_routing", "weight": 20, "signals": [r"haiku.*sonnet|sonnet.*haiku", r"select_model", r"model_selection", r"if.*model"]},
            {"name": "loop_detection", "weight": 15, "signals": [r"max_iterations", r"max_steps", r"MAX_LOOPS", r"iteration_limit", r"step.*limit"]},
            {"name": "max_tokens_config", "weight": 15, "signals": [r"max_tokens\s*=", r"max_output"]},
        ]
    },
}

GRADE_SCALE = [
    (90, "A", "Production Ready"),
    (75, "B", "Almost There"),
    (50, "C", "Needs Work"),
    (25, "D", "Significant Gaps"),
    (0, "F", "Prototype Only"),
]


def get_grade(score):
    for threshold, letter, label in GRADE_SCALE:
        if score >= threshold:
            return letter, label
    return "F", "Prototype Only"
