import json
import sys
import os
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.metrics_store import metrics
from lib.cache import response_cache
from lib.resilience import circuit_breaker


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        snapshot = metrics.snapshot()
        snapshot["cache_hit_rate"] = round(response_cache.hit_rate, 3)
        snapshot["circuit_breaker_state"] = circuit_breaker.state
        self._respond(200, snapshot)

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors_headers()
        self.end_headers()

    def _respond(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self._cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
