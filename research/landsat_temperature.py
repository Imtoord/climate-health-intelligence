"""Offline Landsat 8/9 L2SP surface temperature research, not air temperature."""
import argparse
import json
import math
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import rasterio
from research.raster_pipeline import open_aligned,manifest,read

SCALE=0.00341802
OFFSET=149.0
# Fill, dilated cloud, cirrus, cloud, cloud shadow, snow, water.
REJECT=0b10111111

def surface_temperature(st_path,qa_path,uncertainty_path,metadata,output,max_uncertainty_k):
    if type(max_uncertainty_k) not in (int,float) or not math.isfinite(max_uncertainty_k) or not 0<max_uncertainty_k<=100:
        raise ValueError("Explicit experimental uncertainty cutoff in kelvin required")
    m=manifest(metadata,("st_b10","qa_pixel","st_qa"))
    if m.get("product")!="Landsat 8/9 Collection 2 Level 2" or m.get("processing_level")!="L2SP":
        raise ValueError("Landsat 8/9 L2SP required")
    sources=m["sources"]
    rows=[sources[k] for k in ("st_b10","qa_pixel","st_qa")]
    if [r["units"] for r in rows]!=["raw DN","bitmask","raw DN"]:
        raise ValueError("Raw temperature, pixel QA and uncertainty bands required")
    if not all(isinstance(r.get("scene_id"),str) and r["scene_id"].strip() for r in rows) or len({r["scene_id"] for r in rows})!=1 or len({r["period"] for r in rows})!=1:
        raise ValueError("Inputs must identify the same scene and acquisition period")
    output=Path(output)
    if output.exists() or output.suffix.lower() not in (".tif",".tiff"):
        raise ValueError("New GeoTIFF required")
    with ExitStack() as stack:
        st,qa,unc=open_aligned(stack,(st_path,qa_path,uncertainty_path))
        if st.dtypes[0]!="uint16" or qa.dtypes[0]!="uint16" or unc.dtypes[0]!="int16":
            raise ValueError("Expected raw uint16 ST_B10/QA_PIXEL and int16 ST_QA")
        if any(d.scales[0]!=1 or d.offsets[0]!=0 for d in (st,qa,unc)):
            raise ValueError("Pre-scaled bands are not accepted")
        s,q,u=map(read,(st,qa,unc))
        qvalid=np.isfinite(q)&(q>=0)&(q<=65535)
        qbits=np.where(qvalid,q,65535).astype(np.uint16)
        clear=qvalid&((qbits&REJECT)==0)
        kelvin=s*SCALE+OFFSET
        uncertainty=u*.01
        valid=np.isfinite(s)&(s>=293)&(s<=65535)&clear&np.isfinite(u)&(u>=0)&(u<=32767)&(uncertainty<=max_uncertainty_k)
        out=np.full(s.shape,-9999,dtype="float32")
        out[valid]=(kelvin[valid]-273.15).astype("float32")
        with rasterio.open(output,"w",driver="GTiff",width=st.width,height=st.height,count=1,dtype="float32",crs=st.crs,transform=st.transform,nodata=-9999,compress="deflate") as dst:
            dst.write(out,1)
            dst.set_band_description(1,"Land surface temperature (Celsius)")
            dst.update_tags(method="Landsat C2 L2SP ST_B10",units="degC",mode=m["mode"],max_uncertainty_k=str(max_uncertainty_k),provenance=json.dumps(m,ensure_ascii=False))
        return {"schema":"chi.landsat-lst.v1","mode":m["mode"],"units":"degC","total_cells":int(s.size),"valid_cells":int(valid.sum()),"valid_fraction":float(valid.mean()),"mean_c":float(out[valid].mean(dtype="float64")) if valid.any() else None,"mean_reported_uncertainty_k":float(uncertainty[valid].mean()) if valid.any() else None,"max_uncertainty_k":max_uncertainty_k,"provenance":m,"limitations":"Single-scene land surface temperature, not air temperature, health risk, or a climate trend. QA cutoff is an operator-selected research filter, not a confidence level."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("st","qa","uncertainty","metadata","output"):p.add_argument("--"+key,required=True)
    p.add_argument("--max-uncertainty-k",type=float,required=True)
    a=p.parse_args()
    print(json.dumps(surface_temperature(a.st,a.qa,a.uncertainty,a.metadata,a.output,a.max_uncertainty_k),allow_nan=False,indent=2))
if __name__=="__main__":main()
