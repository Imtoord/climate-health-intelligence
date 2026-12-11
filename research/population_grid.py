"""Exact same-grid block aggregation of local count rasters; no disaggregation."""
import argparse
import json
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import rasterio
from affine import Affine
from research.raster_pipeline import open_aligned,manifest,read

def aggregate_population(pop_path,metadata,output,factor):
    if type(factor) is not int or not 2<=factor<=32:raise ValueError("Integer aggregation factor 2–32 required")
    m=manifest(metadata,("population",))
    p=m["sources"]["population"]
    if p["units"]!="people per cell":raise ValueError("Population counts per cell required, not density")
    output=Path(output)
    if output.exists() or output.suffix.lower() not in (".tif",".tiff"):raise ValueError("New GeoTIFF required")
    with ExitStack() as stack:
        (ds,)=open_aligned(stack,(pop_path,))
        if ds.scales[0]!=1 or ds.offsets[0]!=0:raise ValueError("Unscaled population counts required")
        if ds.transform.b!=0 or ds.transform.d!=0 or ds.transform.a<=0 or ds.transform.e>=0:raise ValueError("North-up grid required")
        if ds.width%factor or ds.height%factor:raise ValueError("Whole aligned blocks required; no partial edge cells")
        a=read(ds)
        if np.any(np.isfinite(a)&((a<0)|(a>1e9))):raise ValueError("Invalid population count")
        known=np.isfinite(a)
        h,w=ds.height//factor,ds.width//factor
        valid=known.reshape(h,factor,w,factor).all(axis=(1,3))
        sums=np.where(known,a,0).reshape(h,factor,w,factor).sum(axis=(1,3),dtype="float64")
        out=np.where(valid,sums,-9999).astype("float64")
        known_total=float(np.where(known,a,0).sum(dtype="float64"))
        output_total=float(sums[valid].sum(dtype="float64"))
        discarded_known=float(sums[~valid].sum(dtype="float64"))
        if not np.isclose(known_total,output_total+discarded_known,rtol=1e-12,atol=1e-8):raise ValueError("Population accounting failed")
        with rasterio.open(output,"w",driver="GTiff",width=w,height=h,count=1,dtype="float64",crs=ds.crs,transform=ds.transform*Affine.scale(factor,factor),nodata=-9999,compress="deflate") as dst:
            dst.write(out,1)
            dst.set_band_description(1,"Estimated people per aggregated cell")
            dst.update_tags(method="exact block sum",mode=m["mode"],units="people per cell",provenance=json.dumps(m,ensure_ascii=False))
        return {"schema":"chi.population-aggregation.v1","mode":m["mode"],"factor":factor,"input_cells":int(a.size),"missing_input_cells":int((~known).sum()),"output_cells":int(valid.size),"complete_output_cells":int(valid.sum()),"known_input_population":known_total,"output_population":output_total,"known_population_in_incomplete_blocks":discarded_known,"provenance":m,"limitations":"Complete blocks only; missing cells are not treated as zero. No reprojection, redistribution, population exposure, or individual locations inferred."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("population","metadata","output"):p.add_argument("--"+key,required=True)
    p.add_argument("--factor",type=int,required=True);a=p.parse_args()
    print(json.dumps(aggregate_population(a.population,a.metadata,a.output,a.factor),allow_nan=False,indent=2))
if __name__=="__main__":main()
