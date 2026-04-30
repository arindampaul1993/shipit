import json
import time
import uuid


def log_event(event_type, **kwargs):
    entry = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "request_id": kwargs.pop("request_id", str(uuid.uuid4())[:8]),
        "event": event_type,
    }
    entry.update(kwargs)
    print(json.dumps(entry))
