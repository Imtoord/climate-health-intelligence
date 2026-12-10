"""Offline research raster pipeline; only operator-provided local GeoTIFFs."""
import argparse
import json
import math
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import rasterio

MAX_CELLS=1_000_000

def open_aligned(stack, paths):
    datasets=[]
    for filename in paths:
        p=Path(filename)
        if not p.is_file() or p.suffix.lower() not in (".tif",".tiff"):
            raise ValueError("Local GeoTIFF required")
        ds=stack.enter_context(rasterio.open(p))
        if ds.driver!="GTiff" or ds.count!=1 or not ds.crs or ds.width*ds.height>MAX_CELLS:
            raise ValueError("Single-band georeferenced GeoTIFF of at most 1M cells required")
        if ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d==0:
            raise ValueError("Degenerate transform")
        if datasets:
            ref=datasets[0]
            if (ds.crs,ds.transform,ds.width,ds.height)!=(ref.crs,ref.transform,ref.width,ref.height):
                raise ValueError("Grids differ; explicit scientifically justified alignment required")
        datasets.append(ds)
    return datasets

def read(ds):
    return ds.read(1,masked=True).astype("float64").filled(np.nan)

def reflectance(ds):
    a=read(ds)*ds.scales[0]+ds.offsets[0]
    return np.where(np.isfinite(a)&(a>=0)&(a<=1),a,np.nan)

def manifest(path,required):
    m=json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(m,dict) or m.get("mode") not in ("synthetic","research-input"):
        raise ValueError("Manifest must explicitly identify synthetic/research-input provenance")
    sources=m.get("sources",{})
    for key in required:
        row=sources.get(key,{})
        if not all(isinstance(row.get(k),str) and row[k].strip() for k in ("dataset","version","license","period","units")):
            raise ValueError("Missing source provenance: "+key)
    return m

def ndvi_raster(red_path,nir_path,quality_path,metadata,output):
    m=manifest(metadata,("red","nir","quality"))
    if m["sources"]["red"]["units"]!="reflectance" or m["sources"]["nir"]["units"]!="reflectance" or m["sources"]["quality"]["units"]!="valid=1":
        raise ValueError("Require scaled reflectance and a reviewed binary quality mask")
    if m["sources"]["red"]["period"]!=m["sources"]["nir"]["period"] or m["sources"]["red"]["period"]!=m["sources"]["quality"]["period"]:
        raise ValueError("Band and quality periods differ")
    output=Path(output)
    if output.exists() or output.suffix.lower() not in (".tif",".tiff"):
        raise ValueError("Output must be a new GeoTIFF")
    with ExitStack() as stack:
        red,nir,quality=open_aligned(stack,(red_path,nir_path,quality_path))
        r,n,q=reflectance(red),reflectance(nir),read(quality)
        valid=(q==1)&np.isfinite(r)&np.isfinite(n)&((r+n)>0)
        out=np.full(r.shape,-9999,dtype="float32")
        out[valid]=((n[valid]-r[valid])/(n[valid]+r[valid])).astype("float32")
        with rasterio.open(output,"w",driver="GTiff",width=red.width,height=red.height,count=1,dtype="float32",crs=red.crs,transform=red.transform,nodata=-9999,compress="deflate") as dst:
            dst.write(out,1)
            dst.update_tags(method="NDVI",mode=m["mode"],provenance=json.dumps(m,ensure_ascii=False))
        return {"schema":"chi.ndvi.v1","mode":m["mode"],"valid_cells":int(valid.sum()),"total_cells":int(valid.size),"mean":float(out[valid].mean()) if valid.any() else None,"provenance":m,"output":str(output)}

def exposure_raster(pop_path,hazard_path,metadata,threshold,units):
    if not math.isfinite(threshold):
        raise ValueError("Finite threshold required")
    m=manifest(metadata,("population","hazard"))
    if m["sources"]["population"]["units"]!="people per cell" or m["sources"]["hazard"]["units"]!=units:
        raise ValueError("Population count and matching hazard units required")
    with ExitStack() as stack:
        pop,hazard=open_aligned(stack,(pop_path,hazard_path))
        p,h=read(pop),read(hazard)
        known=np.isfinite(p)&(p>=0)
        covered=known&np.isfinite(h)
        exposed=covered&(h>=threshold)
        total=float(p[known].sum())
        available=float(p[covered].sum())
        return {"schema":"chi.population-exposure.v1","mode":m["mode"],"known_population":total,"covered_population":available,"estimated_exposed_population":float(p[exposed].sum()) if covered.any() else None,"population_coverage":available/total if total else None,"missing_population_cells":int((~known).sum()),"missing_hazard_cells":int((known&~np.isfinite(h)).sum()),"threshold":threshold,"hazard_units":units,"provenance":m,"limitations":"Grid-aligned estimates, not individual health outcomes; no downscaling or implied causal relationship."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="command",required=True)
    n=subs.add_parser("ndvi")
    for arg in ("red","nir","quality","metadata","output"):n.add_argument("--"+arg,required=True)
    e=subs.add_parser("exposure")
    for arg in ("population","hazard","metadata","units"):e.add_argument("--"+arg,required=True)
    e.add_argument("--threshold",required=True,type=float)
    args=parser.parse_args()
    if args.command=="ndvi": result=ndvi_raster(args.red,args.nir,args.quality,args.metadata,args.output)
    else: result=exposure_raster(args.population,args.hazard,args.metadata,args.threshold,args.units)
    print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))
if __name__=="__main__":
    main()
