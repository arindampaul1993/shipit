import hashlib
import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, max_size=100, ttl=3600):
        self.store = OrderedDict()
        self.max_size = max_size
        self.ttl = ttl
        self.hits = 0
        self.misses = 0

    def _key(self, text):
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    def get(self, text):
        key = self._key(text)
        if key in self.store:
            entry = self.store[key]
            if time.time() - entry["ts"] < self.ttl:
                self.store.move_to_end(key)
                self.hits += 1
                return entry["value"]
            del self.store[key]
        self.misses += 1
        return None

    def set(self, text, value):
        key = self._key(text)
        self.store[key] = {"value": value, "ts": time.time()}
        if len(self.store) > self.max_size:
            self.store.popitem(last=False)

    @property
    def hit_rate(self):
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0


response_cache = LRUCache(max_size=100, ttl=3600)
