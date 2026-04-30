import time


class TokenBudget:
    def __init__(self, per_request=8000, daily=500000):
        self.per_request = per_request
        self.daily = daily
        self.used_today = 0
        self.day_start = time.time()

    def _reset_if_new_day(self):
        if time.time() - self.day_start > 86400:
            self.used_today = 0
            self.day_start = time.time()

    def check(self, estimated_tokens):
        self._reset_if_new_day()
        if estimated_tokens > self.per_request:
            return False, f"Request tokens ({estimated_tokens}) exceeds per-request limit ({self.per_request})"
        if self.used_today + estimated_tokens > self.daily:
            return False, "Daily token budget exhausted"
        return True, ""

    def record(self, actual_tokens):
        self._reset_if_new_day()
        self.used_today += actual_tokens

    @property
    def remaining_daily(self):
        self._reset_if_new_day()
        return self.daily - self.used_today


budget = TokenBudget(per_request=8000, daily=500000)
