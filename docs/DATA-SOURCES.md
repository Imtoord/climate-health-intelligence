# Data provenance
- Geocoding: https://open-meteo.com/en/docs/geocoding-api — worldwide search, translated place names where available, GeoNames attribution.
- Weather: https://open-meteo.com/en/docs — model-derived current estimates and seven-day outlook, Celsius and local model timezone.
- Air: https://open-meteo.com/en/docs/air-quality-api — Open-Meteo/CAMS modeled concentrations and provider US AQI, approx. 45 km global and 11 km European model grids. Not station measurements or street-level data. See provider attribution details before redistribution.
- Terms: https://open-meteo.com/en/terms and https://open-meteo.com/en/pricing — free hosted service for non-commercial use subject to limits. Data license and hosted service permissions differ.
- Missing values remain missing; demo is explicitly synthetic. Retrieval timestamp is not model initialization time. No individualized advice or combined health score.

## Historical weather and maps
- ERA5 reanalysis via Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api. A thirty-day UTC date selection ending eight days before today allows for provider delays; results use the selected site's model timezone and native model resolution. Means and totals show coverage and are not climate trends.
- OpenStreetMap: https://www.openstreetmap.org/copyright; opt-in map embeds show selected coordinates, not hazards or population exposure. Coordinates and IP are transmitted to OSM when the map is opened. No tiles are downloaded in demo mode. Attribution remains visible. Review provider usage terms before scaling.
