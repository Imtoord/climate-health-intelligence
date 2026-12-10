# V0.25 — satellite temperature and population grid research
V0.24.1 baseline CI 48597825997: all seven jobs passed. The 28-case editorial BM25 development benchmark at k=3 had recall 1.0 and MRR 1.0 on 22 positives, precision 0.2619047619 across all cases, and zero false positives on six negatives. No real E5 model inference or independent benchmark.
## Data access decision
USGS EarthExplorer offers archive downloads at no data charge, subject to access requirements. Earth Search is a free STAC catalogue, but Landsat assets in requester-pays buckets can incur costs. Do not automatically sign in, download assets or incur AWS charges. Microsoft Planetary Computer is another candidate for public STAC and time-limited asset tokens; verify terms, limits and actual provider contract before any integration. WorldPop Global2 R2025A provides estimated people per cell, including 100 m and 1 km products; review exact product, reference year, constrained/unconstrained method and license (some products differ). The WorldPop Community guidance and a Rasterio user discussion on population resampling informed the design; they are not independent accuracy validation.
## Local research implementation
Landsat 8/9 Collection 2 L2SP only: aligned original ST_B10 (uint16), QA_PIXEL (uint16), ST_QA (int16) and operator-attested common scene/period. ST Kelvin = DN*0.00341802+149; Celsius = Kelvin-273.15. Uncertainty = ST_QA*0.01 K. Reject fill, cloud, dilated cloud, cirrus, shadow, snow, water, missing/invalid uncertainty and values over the explicitly chosen experimental cutoff. Do not confuse LST with air temperature, apparent temperature or health risk. Output a new GeoTIFF, valid-cell fraction and mean of valid cells. Mean reported per-cell uncertainty is not uncertainty of the spatial mean. Native thermal resolution and output grid spacing differ; no claimed spatial enhancement. The mask does not address every emissivity/cloud-edge artifact. Provenance is attested, not independently validated.
Population aggregation: exact integer block sums only on complete north-up same-CRS grids with unscaled counts; no arbitrary resampling, interpolation or disaggregation. Missing cells invalidate their output block; separately report known counts in incomplete blocks. Verify known input total = output total + excluded known total. No human locations, exposure estimate, real provider download or climate trend.
## Verification
Run `python -m unittest discover -s test -p 'test_satellite_population.py'` with existing GIS requirements. Synthetic aligned rasters only. CI includes the new test after the existing Landsat test. Real scenes, metadata, uncertainty and count-conservation validation on actual WorldPop data remain release gates; separate exposure pipeline needs scale, alignment and temporal support validation.
## Sources
- https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature
- https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products
- https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands
- https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2
- https://science.nasa.gov/earth/earth-observatory/global-maps/land-surface-temperature/
- https://www.usgs.gov/landsat-missions/landsat-data-access
- https://www.usgs.gov/landsat-missions/landsat-commercial-cloud-data-access
- https://planetarycomputer.microsoft.com/docs/concepts/sas/
- https://api.worldpop.org/v3/documentation
- https://www.worldpop.org/choosing-the-right-worldpop-population-data-for-you/
- https://community.worldpop.org/t/choosing-the-right-worldpop-data-for-you/27
- https://rasterio.groups.io/g/main/topic/rasterio_read_outshape/81388210
- https://gdal.org/en/stable/programs/gdalwarp.html
No billing, real credentials, deployment or main merge.
