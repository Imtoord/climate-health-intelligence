"""Offline Landsat 8/9 C2 L2 NDVI. Operator-provided, aligned raw DN windows."""
import argparse
import json
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import rasterio
from research.raster_pipeline import open_aligned, manifest, read

SCALE=0.0000275
OFFSET=-0.2
# Fill, dilated cloud, cirrus, cloud, cloud shadow, snow.
REJECT_PIXEL=0b111111

def landsat_ndvi(red_path,nir_path,qa_path,saturation_path,metadata,output):
    m=manifest(metadata,("red","nir","qa_pixel","qa_radsat"))
    if m.get("product")!="Landsat 8/9 Collection 2 Level 2":
        raise ValueError("Explicit Landsat 8/9 C2 L2 product required")
    entries=m["sources"]
    if entries["red"]["units"]!="raw DN" or entries["nir"]["units"]!="raw DN" or any(entries[k]["units"]!="bitmask" for k in ("qa_pixel","qa_radsat")):
        raise ValueError("Require raw DN and original QA bitmasks")
    if len({x["period"] for x in entries.values()})!=1 or len({x.get("scene_id") for x in entries.values()})!=1 or not all(isinstance(x.get("scene_id"),str) and x["scene_id"].strip() for x in entries.values()):
        raise ValueError("All inputs must originate from the same explicitly identified scene")
    output=Path(output)
    if output.exists() or output.suffix.lower() not in (".tif",".tiff"):
        raise ValueError("New GeoTIFF output required")
    with ExitStack() as stack:
        red,nir,qa,sat=open_aligned(stack,(red_path,nir_path,qa_path,saturation_path))
        if any(d.dtypes[0]!="uint16" for d in (red,nir,qa,sat)):
            raise ValueError("Expected original uint16 bands")
        if any(d.scales[0]!=1 or d.offsets[0]!=0 for d in (red,nir)):
            raise ValueError("Raw DN expected; pre-scaled input not accepted")
        r0,n0,q,s=map(read,(red,nir,qa,sat))
        qvalid=np.isfinite(q)&(q>=0)&(q<=65535)
        qbits=np.where(qvalid,q,65535).astype(np.uint16)
        r,n=r0*SCALE+OFFSET,n0*SCALE+OFFSET
        valid=(r0>0)&(n0>0)&np.isfinite(r)&np.isfinite(n)&(r>=0)&(r<=1)&(n>=0)&(n<=1)&((r+n)>0)&qvalid&((qbits&REJECT_PIXEL)==0)&np.isfinite(s)&(s==0)
        values=np.full(r.shape,-9999,dtype="float32")
        values[valid]=((n[valid]-r[valid])/(n[valid]+r[valid])).astype("float32")
        with rasterio.open(output,"w",driver="GTiff",width=red.width,height=red.height,count=1,dtype="float32",crs=red.crs,transform=red.transform,nodata=-9999,compress="deflate") as dst:
            dst.write(values,1)
            dst.update_tags(method="Landsat C2 L2 NDVI",mode=m["mode"],provenance=json.dumps(m,ensure_ascii=False))
        return {"schema":"chi.landsat-ndvi.v1","mode":m["mode"],"valid_cells":int(valid.sum()),"total_cells":int(valid.size),"mean":float(values[valid].mean()) if valid.any() else None,"limitations":"Conservative QA screen; no independent imagery validation or health inference.","provenance":m}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("red","nir","qa","saturation","metadata","output"):p.add_argument("--"+name,required=True)
    a=p.parse_args()
    print(json.dumps(landsat_ndvi(a.red,a.nir,a.qa,a.saturation,a.metadata,a.output),allow_nan=False,indent=2))
if __name__=="__main__": main()
