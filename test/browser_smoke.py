"""Deterministic browser smoke tests; all environmental responses mocked."""
import json
import subprocess
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:8080"
server = subprocess.Popen(["node", "server.mjs"])
try:
    for _ in range(50):
        try:
            with urlopen(BASE, timeout=1):
                break
        except OSError:
            time.sleep(.1)
    else:
        raise RuntimeError("Local server unavailable")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        weather = {"timezone":"UTC","current":{"time":"2027-01-01T00:00","temperature_2m":30,"relative_humidity_2m":60,"apparent_temperature":32},"daily":{"time":["2027-01-01"],"temperature_2m_max":[31],"temperature_2m_min":[20]},"hourly":{"time":["2027-01-01T01:00"],"temperature_2m":[30],"relative_humidity_2m":[60]}}
        air = {"timezone":"UTC","current":{"time":"2027-01-01T00:00","us_aqi":50,"pm2_5":10,"pm10":20}}
        def reply(route, payload):
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin":"*"}, body=json.dumps(payload))
        page.route("https://geocoding-api.open-meteo.com/**", lambda route: reply(route, {"results":[{"name":"Example","country":"Test country","latitude":1,"longitude":2}]}))
        page.route("https://api.open-meteo.com/**", lambda route: reply(route, weather))
        page.route("https://air-quality-api.open-meteo.com/**", lambda route: reply(route, air))
        page.goto(BASE)
        expect(page.locator("#dashboard")).to_be_hidden()
        page.locator("#demo").click()
        expect(page.locator("#mode")).to_contain_text("SIMULATED")
        expect(page.locator("#hourly-weather tbody tr")).to_have_count(24)
        page.locator("#unit").click()
        expect(page.locator("#metrics")).to_contain_text("86°F")
        page.locator("#language").click()
        expect(page.locator("html")).to_have_attribute("dir","rtl")
        expect(page.locator("#metrics")).to_contain_text("مؤشر الحرارة في الظل")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#language").click()
        page.locator("#query").fill("Example")
        page.locator("#search button[type=submit]").click()
        page.locator("#results button").first.click()
        expect(page.locator("#location")).to_contain_text("Example")
        expect(page.locator("#mode")).to_have_text("MODEL ESTIMATES")
        expect(page.locator("#hourly-weather tbody tr")).to_have_count(1)
        page.unroute("https://air-quality-api.open-meteo.com/**")
        page.route("https://air-quality-api.open-meteo.com/**", lambda route: route.abort())
        page.locator("#search button[type=submit]").click()
        page.locator("#results button").first.click()
        expect(page.locator("#status")).to_have_text("Some data is unavailable.")
        page.unroute("https://api.open-meteo.com/**")
        page.route("https://api.open-meteo.com/**", lambda route: route.abort())
        page.locator("#search button[type=submit]").click()
        page.locator("#results button").first.click()
        expect(page.locator("#status")).to_contain_text("Unable to retrieve")
        expect(page.locator("#dashboard")).to_be_hidden()
        assert not errors, errors
        browser.close()
    print("Browser smoke scenarios passed")
finally:
    server.terminate()
    server.wait(timeout=5)
