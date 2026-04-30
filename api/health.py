import json
import sys
import os
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.resilience import circuit_breaker


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._respond(200, {
            "status": "healthy",
            "circuit_breaker": circuit_breaker.state,
        })

    def _respond(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
