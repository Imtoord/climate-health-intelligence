# NASA POWER integration
Official reference: https://power.larc.nasa.gov/docs/tutorials/service-data-request/api/
Endpoint: https://power.larc.nasa.gov/api/temporal/daily/point
The public daily point API is used without a key. This is a modeled, gridded meteorological dataset, not an imagery ingestion pipeline, ground station network or individual health assessment.
Request: community AG, T2M, RH2M, PRECTOTCORR, UTC, 30 calendar days ending 30 days before the request date. Accept only known units and finite in-range values; provider fill values remain missing. The delay is a product choice to reduce recent-data availability problems, not a provider guarantee. Results are kept separate from ERA5 and forecast data; report includes source and retrieval time. A request is sent only after user action. No synthetic mode provider requests.
Real response/CORS and geographic coverage still require a live smoke test. The NASA endpoint was not accessible through the research browser; deterministic fixtures are not proof of live connectivity.
