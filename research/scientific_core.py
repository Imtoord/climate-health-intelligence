"""Research primitives. Not a validated health-risk model."""
import math

def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

def ndvi(nir, red):
    """NDVI from comparable, quality-screened reflectances; None for invalid data."""
    if not all(finite(x) and 0 <= x <= 1 for x in (nir, red)) or nir + red == 0:
        return None
    return (nir-red)/(nir+red)

def exposure(cells, threshold):
    """Estimated population in aligned, mutually disjoint cells above threshold.
    Caller must establish spatial alignment, period, coverage and units.
    Missing population and missing hazard data remain explicitly unknown.
    """
    if not finite(threshold):
        raise ValueError("Invalid threshold")
    ids=set()
    total=covered=exposed=0.0
    unknown=missing_population=0
    for cell in cells:
        key=cell["id"]
        if key in ids:
            raise ValueError("Duplicate cell")
        ids.add(key)
        pop=cell.get("population")
        hazard=cell.get("hazard")
        if not finite(pop) or pop < 0:
            missing_population+=1
            continue
        total+=pop
        if not finite(hazard):
            unknown+=1
            continue
        covered+=pop
        if hazard >= threshold:
            exposed+=pop
    return {"known_population":total,"covered_population":covered,
            "estimated_exposed_population":exposed if covered else None,
            "population_coverage":covered/total if total else None,
            "missing_hazard_cells":unknown,"missing_population_cells":missing_population,
            "limitations":"Input must be aligned and non-overlapping; not a health outcome."}

def forecast_metrics(pairs):
    """Paired valid predictions/observations, in the same units and time support."""
    errors=[]
    count=0
    for prediction, observed in pairs:
        count+=1
        if finite(prediction) and finite(observed):
            errors.append(prediction-observed)
    n=len(errors)
    return {"pairs":n,"missing_pairs":count-n,
            "mae":sum(abs(e) for e in errors)/n if n else None,
            "rmse":math.sqrt(sum(e*e for e in errors)/n) if n else None,
            "bias":sum(errors)/n if n else None}
