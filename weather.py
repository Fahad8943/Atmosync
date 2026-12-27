"""Run with python weather.py or python weather.py --preview."""
import argparse
from getpass import getpass
import json
import logging
import math
import os
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pusher
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
CITIES = {"Mumbai": (19.076, 72.878), "Delhi": (28.614, 77.209),
          "Bengaluru": (12.972, 77.595)}
URL = "https://api.open-meteo.com/v1/forecast"
INTERVAL = 30
latest = None
public_config = {}


def number(value):
    if type(value) in (int, float) and math.isfinite(value):
        return round(value, 1)
    return None


def clean(city, data):
    current = data.get("current") if isinstance(data, dict) else None
    if not isinstance(current, dict):
        current = {}
    try:
        stamp = datetime.strptime(current.get("time"), "%Y-%m-%dT%H:%M")
        observed = stamp.isoformat() + "Z"  # requested in GMT
    except (ValueError, TypeError):
        observed = None
    wind = number(current.get("wind_speed_10m"))
    return {"city": city, "temperature": number(current.get("temperature_2m")),
            "wind": wind if wind is not None and wind >= 0 else None,
            "time": observed}


def fetch(city):
    lat, lon = CITIES[city]
    params = {"latitude": lat, "longitude": lon, "timezone": "GMT",
              "current": "temperature_2m,wind_speed_10m",
              "temperature_unit": "celsius", "wind_speed_unit": "kmh"}
    try:
        response = requests.get(URL, params=params, timeout=6)
        response.raise_for_status()
        return clean(city, response.json())
    except (requests.RequestException, ValueError, OverflowError) as exc:
        logging.warning("%s unavailable (%s)", city, type(exc).__name__)
        return clean(city, {})


def update(client):
    global latest
    rows = [fetch(city) for city in CITIES]
    latest = {"cities": rows, "sent": datetime.now(timezone.utc).isoformat()}
    if client:
        try:
            client.trigger("weather", "weather-update", latest)
        except Exception as exc:
            # Only log the status code. Response text may contain sensitive data.
            code = str(exc).partition(":")[0]
            if isinstance(exc, pusher.errors.PusherBadStatus) and code.isdigit() and len(code) == 3:
                logging.warning("Publish failed (HTTP %s), retry next cycle", code)
                return
            logging.warning("Publish failed (%s), retry next cycle", type(exc).__name__)
            return
    logging.info("%s %s", "Published" if client else "Preview", latest)


class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = (ROOT / "index.html").read_bytes()
            mime = "text/html"
        elif self.path in ("/config", "/latest"):
            body = json.dumps(public_config if self.path == "/config" else latest).encode()
            mime = "application/json"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prompt", action="store_true", help="Enter Pingloop credentials for this run only")
    mode.add_argument("--preview", action="store_true", help="Skip Pusher and poll locally")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    client = None
    if not args.preview:
        if args.prompt:
            config = {"app_id": input("Pingloop app ID: ").strip(),
                      "key": getpass("App key (hidden): ").strip(),
                      "secret": getpass("App secret (hidden): ").strip()}
        else:
            load_dotenv(ROOT / ".env")
            config = {k: os.getenv("PINGLOOP_" + k.upper(), "").strip()
                      for k in ("app_id", "key", "secret")}
        if not all(config.values()):
            parser.error("Provide all three values via --prompt or .env, or use --preview")
        client = pusher.Pusher(**config, host="api-uk.pingloop.dev", port=443, ssl=True, timeout=5)
        public_config.update(key=config["key"])

    with ThreadingHTTPServer(("127.0.0.1", 8000), Dashboard) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        logging.info("Open http://127.0.0.1:8000")
        try:
            while True:
                start = time.monotonic()
                update(client)
                time.sleep(max(0, INTERVAL - (time.monotonic() - start)))
        except KeyboardInterrupt:
            server.shutdown()


if __name__ == "__main__":
    main()
