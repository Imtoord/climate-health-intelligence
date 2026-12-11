"""Aggregate-only, offline co-location of aligned population and land surface temperature."""
import argparse
from contextlib import ExitStack
from datetime import date
import json
import math
from pathlib import Path
import numpy as np
from research.raster_pipeline import open_aligned,read,manifest

def colocate(population,lst,metadata):
    m=manifest(metadata,("population","surface_temperature"))
    p,s=(m["sources"][k] for k in ("population","surface_temperature"))
    if p["units"]!="people per cell" or s["units"]!="degC":
        raise ValueError("Unscaled counts and Celsius surface temperature required")
    year=p.get("reference_year")
    if type(year) is not int or not 1900<=year<=2100 or p["period"]!=str(year):
        raise ValueError("Explicit annual population reference year required")
    day=date.fromisoformat(s["period"])
    if day.isoformat()!=s["period"] or day.year!=year:
        raise ValueError("Scene date and population reference year must match")
    scene=s.get("scene_id")
    if not isinstance(scene,str) or not scene.strip():
        raise ValueError("Explicit scene identifier required")
    with ExitStack() as stack:
        pop,st=open_aligned(stack,(population,lst))
        if any(d.scales[0]!=1 or d.offsets[0]!=0 for d in (pop,st)):
            raise ValueError("Pre-scaled values not accepted")
        tags=st.tags()
        if tags.get("method")!="Landsat C2 L2SP ST_B10" or tags.get("units")!="degC" or tags.get("mode")!=m["mode"]:
            raise ValueError("Expected CHI Landsat LST output with matching mode")
        upstream=json.loads(tags.get("provenance","{}"))
        if upstream.get("mode")!=m["mode"] or upstream.get("product")!="Landsat 8/9 Collection 2 Level 2" or upstream.get("processing_level")!="L2SP":
            raise ValueError("Invalid upstream provenance")
        for key,units in (("st_b10","raw DN"),("qa_pixel","bitmask"),("st_qa","raw DN")):
            row=upstream.get("sources",{}).get(key,{})
            if row.get("scene_id")!=scene or row.get("period")!=day.isoformat() or row.get("units")!=units or not all(isinstance(row.get(k),str) and row[k].strip() for k in ("dataset","version","license")):
                raise ValueError("Upstream scene provenance mismatch")
        a,b=read(pop),read(st)
        if np.any(np.isfinite(a)&((a<0)|(a>1e9))) or np.any(np.isfinite(b)&((b<-125)|(b>101))):
            raise ValueError("Invalid finite raster values")
        known=np.isfinite(a)
        valid=np.isfinite(b)
        common=known&valid
        n=int(a.size)
        total=float(a[known].sum(dtype="float64"))
        covered=float(a[common].sum(dtype="float64"))
        uncovered=float(a[known&~valid].sum(dtype="float64"))
        if not math.isclose(total,covered+uncovered,rel_tol=1e-12,abs_tol=1e-8):
            raise ValueError("Population accounting mismatch")
        mean=float(b[common].mean(dtype="float64")) if common.any() else None
        weighted=float(np.sum(a[common]*b[common],dtype="float64")/covered) if covered>0 else None
        return {"schema":"chi.grid-colocation.v1","mode":m["mode"],"units":"degC",
          "reference_year":year,"scene_date":day.isoformat(),"total_cells":n,
          "known_population_cells":int(known.sum()),"valid_surface_cells":int(valid.sum()),
          "common_cells":int(common.sum()),"known_population":total,"covered_population":covered,
          "uncovered_known_population":uncovered,"known_population_coverage":covered/total if total>0 else None,
          "common_cell_mean_c":mean,"population_weighted_surface_mean_c":weighted,
          "provenance":m,"upstream_surface_provenance":upstream,
          "limitations":"Descriptive overlap of annual estimated resident counts and one surface-temperature scene, not concurrent presence, personal heat exposure, air temperature, health risk or a climate trend. Missing cells are not zero. Alignment and metadata are operator-attested."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("population","lst","metadata"):p.add_argument("--"+k,required=True)
    p.add_argument("--output")
    a=p.parse_args()
    result=json.dumps(colocate(a.population,a.lst,a.metadata),ensure_ascii=False,indent=2,allow_nan=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(result+"\n")
    else:print(result)
if __name__=="__main__":main()
