# V0.9 scientific and raster lab
## Thermal indices
Optional offline Python module uses pythermalcomfort 4.8.1. UTCI requires air temperature (C), mean radiant temperature (C), wind at 10 m (m/s), relative humidity (%). Library applicability checks remain enabled, including vapor pressure limits. WBGT requires actual natural wet-bulb and globe temperature, explicit direct solar status and dry-bulb temperature when solar load is present. Missing or invalid values yield null. Conservative WBGT input bounds are product guards, not certification. Neither indicator is a personal medical assessment or work clearance. Do not substitute heat index or ordinary wet-bulb temperature for WBGT.
Reference: https://pythermalcomfort.readthedocs.io/en/stable/documentation/models.html
Install: python -m pip install -r research/requirements-thermal.txt
Run: python -m research.thermal_lab input.json
Input example (synthetic library reference): {"mode":"synthetic","source":"Published library example","utci":{"air_c":25,"mean_radiant_c":25,"wind_10m_ms":1,"relative_humidity_pct":50},"wbgt":{"natural_wet_bulb_c":25,"globe_c":32,"direct_solar":false}}
## Landsat NDVI
Local, aligned uint16 Landsat 8/9 Collection 2 Level 2 surface reflectance B4 (red), B5 (NIR), QA_PIXEL and QA_RADSAT. Caller must supply raw DN windows from the same scene. Apply reflectance = DN * 0.0000275 - 0.2; reject zero fill, out-of-range reflectance, QA_PIXEL bits 0–5 (fill, dilated cloud, cirrus, cloud, cloud shadow, snow), and any nonzero QA_RADSAT (conservative screen). Aerosol QA and other scene-specific checks remain future work. No automatic resampling; use existing bounded grid checks. Manifest mode synthetic or research-input, product exactly Landsat 8/9 Collection 2 Level 2, sources red/nir/qa_pixel/qa_radsat each with dataset, version, license, period, scene_id, units (raw DN for bands; bitmask for QA). Source identity is operator-attested and not automatically authenticated.
References: https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products ; https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands
Install: python -m pip install -r research/requirements-gis.txt
Run: python -m research.landsat_lab --red red.tif --nir nir.tif --qa qa.tif --saturation sat.tif --metadata manifest.json --output ndvi.tif
## Geographic layer export
Run: python -m research.raster_export ndvi.tif ndvi.geojson
Export up to 2500 native cells, transforming corners to WGS84. Nodata omitted; each polygon preserves native row/column and value. Reject unsupported antimeridian geometries. Source grid metadata and provenance retained. Intended for small research previews, not web-scale tiles. Synthetic exports never represent observed real locations. No public web rendering integration yet.
Reference: https://rasterio.readthedocs.io/en/stable/api/rasterio.warp.html
## Validation
CI tests use documented thermal reference examples and synthetic Landsat rasters. Passing tests do not establish real imagery accuracy, public health validity or live provider performance. Real approved scene acquisition, source metadata verification, aerosol masking, independent scientific review and geographic layer UI remain open.
