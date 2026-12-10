# V0.26 climate history foundation
V0.25.3 final CI 48650733777 passed all seven groups.
The offline JavaScript engine accepts one operator-attested site, dataset, version, license and monthly UTC-calendar mean 2m air-temperature series in degrees Celsius. It computes twelve separate 1991–2020 reference means, requiring all 30 valid values for each calendar month (a deliberately conservative CHI research policy, not a claim of WMO certification). The post-2020 target period is explicit and excludes the month containing asOf. Missing months stay null; no interpolation. Annual summaries require 12 paired months, using the target year's day counts for both target and corresponding reference means, including leap years. Partial years do not produce annual statistics. No trend inference, causal attribution, forecast or medical interpretation. Source metadata and monthly input completeness are not independently verified. No real provider downloads, UI integration or external calls.
## Run
From root, Node 22:
```sh
node research/climate_history.mjs input.json new-output.json
node --test test/climate-history.test.mjs
```
Input schema chi.climate-monthly-input.v1: mode synthetic or research-input, variable temperature_2m, units degC, timeSupport UTC-calendar-month-mean, site{id,spatialSupport}, source{dataset,version,license,type}, asOf YYYY-MM-DD, start/end YYYY-MM (inclusive target), rows[{month,value}] including baseline months; null for missing values. Source type synthetic must match synthetic mode; station and reanalysis are not mixed. Output chi.climate-history.v1 includes baseline coverage, monthly rows and annual summaries. The CLI refuses existing output files.
## References
- https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/climate-services/wmo-climatological-normals
- https://climate.copernicus.eu/climate-bulletin-about-data-and-analysis
- https://www.noaa.gov/explainers/understanding-climate-normals
Next: actual data contract, independent scientific checks and bilingual visualization. No purchase, deployment or main merge.
