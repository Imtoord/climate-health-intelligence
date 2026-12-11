"""Bounded operator-only ingestion and read-only environmental data API."""
import argparse
import json
import math
import os
import re
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.request import Request, urlopen
import psycopg
from psycopg.types.json import Jsonb

ID = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
FIELDS = {
    "open-meteo-weather": {"temperature_2m": (-100, 80), "relative_humidity_2m": (0, 100)},
    "open-meteo-cams": {"us_aqi": (0, 10000), "pm2_5": (0, 100000), "pm10": (0, 100000)},
}
URLS = {
    "open-meteo-weather": "https://api.open-meteo.com/v1/forecast",
    "open-meteo-cams": "https://air-quality-api.open-meteo.com/v1/air-quality",
}
def connect():
    return psycopg.connect(host=os.environ.get("DB_HOST", "db"),
        port=int(os.environ.get("DB_PORT", "5432")), dbname=os.environ.get("DB_NAME", "chi"),
        user=os.environ.get("DB_USER", "chi"), password=os.environ["DB_PASSWORD"], connect_timeout=5,
        options="-c statement_timeout=5000")

def numeric(v):
    return isinstance(v, (float, int)) and not isinstance(v, bool) and math.isfinite(v)

def locations(raw):
    values = json.loads(raw)
    if not isinstance(values, list) or not 1 <= len(values) <= 20:
        raise ValueError("Specify 1–20 operator-selected locations")
    seen = set()
    for p in values:
        if not isinstance(p, dict):
            raise ValueError("Invalid location")
        key, label, lat, lon = (p.get(k) for k in ("id", "label", "latitude", "longitude"))
        if not isinstance(key, str) or not ID.fullmatch(key) or key in seen or not isinstance(label,str) or not 1 <= len(label) <= 160 or not numeric(lat) or not numeric(lon) or abs(lat)>90 or abs(lon)>180:
            raise ValueError("Invalid or duplicate location")
        seen.add(key)
    return values

def normalize(source, document):
    current = document.get("current")
    if not isinstance(current, dict):
        raise ValueError("Missing current data")
    units = document.get("current_units")
    expected = {"temperature_2m":"°C","relative_humidity_2m":"%","us_aqi":"USAQI","pm2_5":"μg/m³","pm10":"μg/m³"}
    if not isinstance(units,dict):
        raise ValueError("Missing current units")
    values = {}
    for key, (low,high) in FIELDS[source].items():
        value = current.get(key)
        unit = units.get(key)
        valid_unit = unit == expected[key] or key in ("pm2_5","pm10") and unit == "µg/m³" or key == "us_aqi" and unit in ("US AQI","USAQI")
        values[key] = value if valid_unit and numeric(value) and low<=value<=high else None
    if all(v is None for v in values.values()):
        raise ValueError("No usable values")
    stamp = datetime.fromisoformat(current["time"])
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    if document.get("utc_offset_seconds") != 0:
        raise ValueError("Expected UTC provider response")
    return stamp.astimezone(timezone.utc), {"values":values,"units":{k:expected[k] for k in values},"provider":"Open-Meteo","source_url":URLS[source]}

def get_live(source,p):
    query = urlencode({"latitude":p["latitude"],"longitude":p["longitude"],"timezone":"GMT","current":",".join(FIELDS[source])})
    url = URLS[source] + "?" + query
    with urlopen(Request(url,headers={"User-Agent":"CHI-research/0.4"}),timeout=12) as response:
        if response.geturl().split("?")[0] != URLS[source]:
            raise ValueError("Unexpected provider redirect")
        raw = response.read(1_000_001)
    if len(raw)>1_000_000:
        raise ValueError("Provider payload too large")
    return normalize(source,json.loads(raw))

def store(p,source,mode,stamp,payload):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO chi.locations(id,label,point) VALUES (%s,%s,ST_SetSRID(ST_MakePoint(%s,%s),4326)::geography)
                ON CONFLICT(id) DO NOTHING""",(p["id"],p["label"],p["longitude"],p["latitude"]))
            cur.execute("SELECT ST_X(point::geometry),ST_Y(point::geometry) FROM chi.locations WHERE id=%s FOR UPDATE",(p["id"],))
            lon,lat = cur.fetchone()
            if abs(lon-p["longitude"])>1e-8 or abs(lat-p["latitude"])>1e-8:
                raise ValueError("Location identifier cannot change coordinates")
            cur.execute("""INSERT INTO chi.observations(location_id,source,mode,model_time,payload)
                VALUES (%s,%s,%s,%s,%s) ON CONFLICT(location_id,source,mode,model_time) DO NOTHING""",(p["id"],source,mode,stamp,Jsonb(payload)))
def ingest(live=False):
    if live:
        if os.environ.get("CHI_ALLOW_NONCOMMERCIAL_LIVE") != "yes":
            raise ValueError("Live ingestion requires operator acceptance of provider terms")
        points=locations(os.environ["CHI_LOCATIONS_JSON"])
        errors=0
        for p in points:
            for source in URLS:
                try:
                    stamp,payload=get_live(source,p)
                    store(p,source,"modeled",stamp,payload)
                except Exception as exc:
                    print("ingestion failed",p["id"],source,type(exc).__name__,flush=True)
                    errors+=1
                time.sleep(1)
        if errors:
            raise RuntimeError("One or more sources failed")
    else:
        p={"id":"synthetic-example","label":"Synthetic example","latitude":0,"longitude":0}
        store(p,"fixture","synthetic",datetime(2027,1,1,tzinfo=timezone.utc),{"values":{"temperature_2m":30,"relative_humidity_2m":55},"units":{"temperature_2m":"°C","relative_humidity_2m":"%"},"provider":"Synthetic test fixture"})
def latest(key,mode):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT DISTINCT ON (source) source,model_time,retrieved_at,payload
                FROM chi.observations WHERE location_id=%s AND mode=%s ORDER BY source,model_time DESC""",(key,mode))
            return [{"source":s,"model_time":mt.isoformat(),"retrieved_at":rt.isoformat(),"payload":v} for s,mt,rt,v in cur.fetchall()]
def list_locations(mode):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT l.id,l.label FROM chi.locations l
                WHERE EXISTS (SELECT 1 FROM chi.observations o WHERE o.location_id=l.id AND o.mode=%s)
                ORDER BY l.id LIMIT 100""",(mode,))
            return [{"id":key,"label":label} for key,label in cur.fetchall()]
class Handler(BaseHTTPRequestHandler):
    def send_json(self,status,value):
        raw=json.dumps(value,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        try:
            if len(self.path)>1024:
                return self.send_json(414,{"error":"invalid request"})
            u=urlsplit(self.path)
            if u.path=="/health/live":
                return self.send_json(200,{"status":"ok"})
            if u.path=="/health/ready":
                with connect() as conn:
                    conn.execute("SELECT 1 FROM chi.observations LIMIT 1")
                return self.send_json(200,{"status":"ready"})
            if u.path=="/v1/locations":
                q=parse_qs(u.query,max_num_fields=4)
                mode=q.get("mode",["modeled"])[0]
                if mode not in ("modeled","synthetic"):
                    return self.send_json(400,{"error":"invalid query"})
                return self.send_json(200,{"mode":mode,"locations":list_locations(mode)})
            if u.path!="/v1/observations/latest":
                return self.send_json(404,{"error":"not found"})
            q=parse_qs(u.query,max_num_fields=4)
            key=q.get("location",[""])[0]
            mode=q.get("mode",["modeled"])[0]
            if not ID.fullmatch(key) or mode not in ("modeled","synthetic"):
                return self.send_json(400,{"error":"invalid query"})
            rows=latest(key,mode)
            return self.send_json(200 if rows else 404,{"schema":"chi.observation.v1","location":key,"mode":mode,"observations":rows,"limitation":"Modeled estimates or explicitly synthetic data; not a clinical assessment."})
        except (ValueError,KeyError):
            self.send_json(400,{"error":"invalid request"})
        except Exception as exc:
            print("request failed",type(exc).__name__,flush=True)
            self.send_json(503,{"error":"temporarily unavailable"})
    def log_message(self,fmt,*args):
        pass
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=("serve","seed","ingest"))
    args=parser.parse_args()
    if args.command=="serve":
        ThreadingHTTPServer(("0.0.0.0",8090),Handler).serve_forever()
    else:
        ingest(args.command=="ingest")
if __name__=="__main__":
    main()
