# V0.26.3 descriptive climate trend foundation

Baseline V0.26.2 head 60d3c2c67d9186e8055dc15dd991c7198cf20af2; CI 48670913287 completed successfully across all seven jobs. This is an offline research engine, not a climate prediction or validated public health model.

## Contract
Use chi.climate-trend-input.v1 with mode synthetic or research-input, variable temperature_2m, units degC, timeSupport UTC-calendar-month-mean, site{id,spatialSupport}, source{dataset,version,license,type}, startYear/endYear (1900–2100, inclusive, maximum 100 years), asOf (valid ISO date after the final requested month), and rows[{month,value}] with unique YYYY-MM identifiers in the requested period. Missing months or explicit null remain missing. Source type synthetic must match synthetic mode. Station and reanalysis sources are not combined. Input provenance and monthly means are operator-attested, not independently validated.

Each annual mean uses calendar-day-weighted monthly means and requires twelve valid months. A descriptive OLS fit is only emitted for at least 30 consecutive complete years. The 30-year rule is a conservative CHI policy, not a WMO or IPCC certification or universal trend threshold. A separate schema is necessary because the existing climate history contract restricts the target period to post-2020 anomalies. This preserves its existing behavior.

The output chi.climate-trend.v1 contains annual means, completeness, abstention reasons, slope in Celsius per year/decade, fitted change between the two endpoint years, fitted values within the observed period, and descriptive R-squared (null for a constant series). No p-value, confidence interval, forecasting, attribution, or health interpretation. Serial correlation, station homogeneity, source uncertainty, structural breaks, and sensitivity to the time window require independent investigation.

## Run
```sh
node research/climate_trend.mjs input.json new-output.json
node --test test/climate-trend.test.mjs
npm test
```
The CLI limits input to 1 MiB and refuses to overwrite existing output. Six smoke cases executed against the same function body in a JavaScript runtime before committing; Node suite and hosted CI must be verified separately. No new dependencies, provider calls, purchases, deployment, or main merge.

## Next
Bilingual workspace and accessible observed/fitted line chart with missingness/abstention states; preserve local-only import and export. Validate real station/reanalysis contracts, sensitivity and autocorrelation-aware uncertainty before inference. Keep scenario simulation separate from descriptive trends.

## Research
- https://climatedataguide.ucar.edu/climate-tools/trend-analysis
- https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-2/
- https://www.ipcc.ch/report/ar6/wg1/figures/technical-summary/ts-ccbox-1-figure-1/
- https://climate.copernicus.eu/climate-indicators/about-data
- https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/climate-services/wmo-climatological-normals
