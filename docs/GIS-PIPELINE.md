# GIS research pipeline (offline)
Official sources: https://github.com/Element84/earth-search (public STAC catalogue), https://hub.worldpop.org/project/categories?id=3 (population count rasters), https://api.worldpop.org/v3/documentation (people per cell), https://rasterio.readthedocs.io/en/stable/ (GeoTIFF processing).
The new research CLI accepts operator-provided local GeoTIFFs. No account, credential or download is required for synthetic tests. Real Sentinel/Landsat scene acquisition and population download, cloud masking, source-specific reflectance scaling/offset verification, hazard-grid alignment and population-conserving aggregation remain separate work. Do not upload private imagery or credentials.
- NDVI requires aligned red/NIR/quality GeoTIFFs, reflectance scale and offset in band metadata, reviewed quality mask (1=valid), and matching source periods. Writes a new NDVI GeoTIFF with nodata and provenance.
- Exposure requires exactly aligned population count and hazard grids, population units people per cell and explicit hazard threshold/units. Missing population and hazard data are reported. No automatic resampling, no invented street-level resolution, no health predictions.
- A provenance JSON manifest contains mode (synthetic or research-input) and sources keyed by red/nir/quality or population/hazard; each contains dataset, version, license, period, units. Research input does not guarantee independent validation.
Install optional research dependencies: python -m pip install -r research/requirements-gis.txt
Run: python -m unittest discover -s test -p 'test_raster_pipeline.py'
CLI: python -m research.raster_pipeline --help
No public maps or satellite tiles are emitted by the web dashboard at this stage. The tests create small synthetic GeoTIFFs; they do not validate scientific results on real imagery.
