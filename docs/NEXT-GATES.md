# Release gates
1. Scientific: compare heat index to published NWS chart/reference cases; independent expert review; UTCI only with air temperature, wind, mean radiant temperature and vapor pressure and tested source algorithm.
2. GIS: select open spatial datasets, retain native grid, record CRS, time and uncertainty. Do not downscale model data into fake street precision. Validate aggregated population estimates with published census totals.
3. Data platform: schema migrations, source versions, licenses, ingestion, retries, caching, budget, rate limits and retention; no health records in initial scope.
4. Institution workflows: design opt-in access control, audit trail, verified guidance and review process; no actual public alerts until local expert and deployment approval.
5. AI: evidence-linked explanation only, cite retrieved sources and refuse unsupported clinical assertions. Keep deterministic scientific computation outside LLM.
6. Release: browser fixtures and live provider smoke tests, accessibility, threat model, license, performance, review and deployment approval. No claims of validated health impact.
