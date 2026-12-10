BEGIN;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS chi;
CREATE TABLE IF NOT EXISTS chi.locations (
 id text PRIMARY KEY CHECK (id ~ '^[a-zA-Z0-9_-]{1,64}$'),
 label text NOT NULL CHECK (length(label) BETWEEN 1 AND 160),
 point geography(Point,4326) NOT NULL,
 CHECK (ST_X(point::geometry) BETWEEN -180 AND 180 AND ST_Y(point::geometry) BETWEEN -90 AND 90)
);
CREATE TABLE IF NOT EXISTS chi.observations (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 location_id text NOT NULL REFERENCES chi.locations(id),
 source text NOT NULL CHECK (source IN ('open-meteo-weather','open-meteo-cams','fixture')),
 mode text NOT NULL CHECK (mode IN ('modeled','synthetic')),
 model_time timestamptz NOT NULL,
 retrieved_at timestamptz NOT NULL DEFAULT now(),
 schema_version integer NOT NULL DEFAULT 1 CHECK (schema_version=1),
 payload jsonb NOT NULL CHECK (jsonb_typeof(payload)='object'),
 CHECK ((mode='synthetic')=(source='fixture')),
 UNIQUE(location_id,source,mode,model_time)
);
CREATE INDEX IF NOT EXISTS observations_latest ON chi.observations(location_id,mode,model_time DESC);
CREATE INDEX IF NOT EXISTS locations_spatial ON chi.locations USING gist(point);
COMMIT;
