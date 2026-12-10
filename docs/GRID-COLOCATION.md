# V0.25.2 grid co-location research
Baseline V0.25.1 final CI 48640285280 passed all seven jobs.
The new offline module accepts a population-count GeoTIFF, a previously produced CHI Landsat L2SP surface-temperature GeoTIFF, and an operator-attested manifest. It requires identical grid shape, CRS and transform, unscaled counts and Celsius values, an explicit annual population reference year matching the scene date's year, and consistent upstream scene metadata. It does not perform reprojection or verify provider authenticity. Same-year pairing does not establish concurrent presence or exact temporal alignment. Counts represent modeled residents, not people physically present at acquisition.
Report known, covered and uncovered known population; count of known population cells, valid temperature cells and common cells; common-cell unweighted and population-weighted surface-temperature means. Missing cells are not zero. Zero denominator returns null. Weighted mean is sum(population * surface temperature) / sum(population) over common cells with known population. This is descriptive co-location, not personal heat exposure, air temperature, health risk or a climate trend. No geographic map, individual record, warning or clinical assessment is generated.
Run from root with existing GIS requirements:
```sh
python -m research.grid_colocation --population population.tif --lst lst.tif --metadata metadata.json --output colocation.json
python -m unittest discover -s test -p 'test_grid_colocation.py' -v
```
Manifest sources: population (dataset, version, license, units='people per cell', period=year as string, reference_year as integer); surface_temperature (dataset, version, license, units='degC', period=ISO date, scene_id). Mode must be synthetic or research-input and match the LST output. No automatic downloads.
## Verification
Four dedicated tests passed locally against byte-for-byte matching Git blobs at caf0383f0795cf9f8392a5e63c0474e550e3c98c (grid_colocation c6035a062c9ecb2fbb4acb79bb39b433f6ef5ea1; raster_pipeline 27237fac21dfb8dabf61af07ef7a64221b4d8da3; landsat_temperature cff29c420199df597ad914348d0cc8d6d94ff33f; test 0c20e0210a249b77b6aff0d70ca104df5d39ca81). Synthetic GeoTIFFs only. Covered count 40 of 60 known, two common cells, null weighted mean for zero counts; shifted grid, mismatched year/scene, negative/scaled counts rejected. Local library versions may differ from CI pins. Attempt to add dedicated CI step did not succeed; existing CI does not exercise these four new tests. Real WorldPop/Landsat pairing, justified grid alignment, provenance validation, UI integration and independent scientific review remain open.
## References
https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature
https://www.usgs.gov/landsat-missions/landsat-collection-2-known-issues
https://www.worldpop.org/methods/populations/
https://hub.worldpop.org/project/categories?id=3
https://rasterio.readthedocs.io/en/stable/topics/masks.html
No purchase, deployment or main merge.
