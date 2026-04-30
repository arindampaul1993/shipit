import time
from collections import Counter


class MetricsStore:
    def __init__(self):
        self.scans_total = 0
        self.scores_by_category = {"resilience": [], "safety": [], "observability": [], "cost_control": []}
        self.overall_scores = []
        self.latencies = []
        self.tokens_used = 0
        self.missing_patterns = Counter()
        self.errors = Counter()
        self.start_time = time.time()

    def record_scan(self, result):
        self.scans_total += 1
        categories = result.get("categories", {})
        for cat, data in categories.items():
            if cat in self.scores_by_category:
                self.scores_by_category[cat].append(data.get("score", 0))
            for finding in data.get("findings", []):
                if finding.get("status") == "missing":
                    self.missing_patterns[finding["pattern"]] += 1
        self.overall_scores.append(result.get("overall_score", 0))

    def record_latency(self, ms):
        self.latencies.append(ms)

    def record_tokens(self, count):
        self.tokens_used += count

    def record_error(self, error_type):
        self.errors[error_type] += 1

    def get_percentile(self, values, p):
        if not values:
            return 0
        sorted_v = sorted(values)
        idx = int(len(sorted_v) * p / 100)
        return sorted_v[min(idx, len(sorted_v) - 1)]

    def snapshot(self):
        avg = lambda lst: sum(lst) / len(lst) if lst else 0
        return {
            "scans_total": self.scans_total,
            "avg_scores": {cat: round(avg(scores), 1) for cat, scores in self.scores_by_category.items()},
            "avg_overall": round(avg(self.overall_scores), 1),
            "common_gaps": [{"pattern": p, "count": c} for p, c in self.missing_patterns.most_common(5)],
            "tokens_used": self.tokens_used,
            "tokens_remaining": 500000 - self.tokens_used,
            "latency": {
                "p50": round(self.get_percentile(self.latencies, 50)),
                "p75": round(self.get_percentile(self.latencies, 75)),
                "p90": round(self.get_percentile(self.latencies, 90)),
                "p99": round(self.get_percentile(self.latencies, 99)),
            },
            "errors": dict(self.errors),
            "uptime_seconds": round(time.time() - self.start_time),
        }


metrics = MetricsStore()
