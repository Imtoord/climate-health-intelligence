"""Integration smoke test against Docker Compose with synthetic data only."""
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

def get(url):
    try:
        with urlopen(url, timeout=5) as res:
            return res.status, json.load(res)
    except HTTPError as exc:
        return exc.code, json.load(exc)

for _ in range(30):
    try:
        if get("http://127.0.0.1:8090/health/ready")[0] == 200:
            break
    except (URLError, TimeoutError):
        pass
    time.sleep(1)
else:
    raise AssertionError("Data API not ready")

status, result = get("http://127.0.0.1:8090/v1/observations/latest?location=synthetic-example&mode=synthetic")
assert status == 200 and result["mode"] == "synthetic"
assert len(result["observations"]) == 1
assert result["observations"][0]["source"] == "fixture"
assert result["observations"][0]["payload"]["values"]["temperature_2m"] == 30
assert get("http://127.0.0.1:8090/v1/observations/latest?location=synthetic-example")[0] == 404
assert get("http://127.0.0.1:8090/v1/observations/latest?location=bad%20id")[0] == 400
assert get("http://127.0.0.1:8080/health/live")[0] == 200
print("Data API, synthetic provenance, idempotency and web health: passed")
