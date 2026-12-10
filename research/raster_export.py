"""Export bounded native-grid NDVI cells as GeoJSON, not a resampled risk surface."""
import argparse
import json
import math
from pathlib import Path
import rasterio
from rasterio.warp import transform_geom

MAX_CELLS=2500

def export_ndvi(path,output):
    path,output=Path(path),Path(output)
    if not path.is_file() or path.suffix.lower() not in (".tif",".tiff") or output.exists() or output.suffix.lower()!=".geojson":
        raise ValueError("Local GeoTIFF and new GeoJSON output required")
    with rasterio.open(path) as ds:
        tags=ds.tags()
        if ds.driver!="GTiff" or ds.count!=1 or not ds.crs or ds.width*ds.height>MAX_CELLS or tags.get("method") not in ("NDVI","Landsat C2 L2 NDVI"):
            raise ValueError("Require georeferenced NDVI window, maximum 2500 native cells")
        provenance=json.loads(tags["provenance"])
        mode=tags.get("mode")
        if mode not in ("synthetic","research-input") or provenance.get("mode")!=mode:
            raise ValueError("Explicit provenance required")
        if ds.transform.a*ds.transform.e-ds.transform.b*ds.transform.d==0:
            raise ValueError("Degenerate grid")
        a=ds.read(1,masked=True)
        features=[]
        for row in range(ds.height):
            for col in range(ds.width):
                if bool(a.mask[row,col]) if getattr(a.mask,"ndim",0)==2 else bool(a.mask):continue
                v=float(a[row,col])
                if not math.isfinite(v) or not -1<=v<=1:continue
                vertices=[ds.transform*p for p in ((col,row),(col+1,row),(col+1,row+1),(col,row+1),(col,row))]
                g=transform_geom(ds.crs,"EPSG:4326",{"type":"Polygon","coordinates":[vertices]},antimeridian_cutting=True)
                if g["type"]!="Polygon":raise ValueError("Antimeridian window not supported")
                ring=g["coordinates"][0]
                if any(not (math.isfinite(x) and math.isfinite(y) and -180<=x<=180 and -90<=y<=90) for x,y in ring) or any(abs(a[0]-b[0])>180 for a,b in zip(ring,ring[1:])):
                    raise ValueError("Unsupported geographic cell")
                features.append({"type":"Feature","geometry":g,"properties":{"row":row,"col":col,"ndvi":v}})
        report={"type":"FeatureCollection","features":features,"chi":{"schema":"chi.ndvi-layer.v1","mode":mode,"source_crs":str(ds.crs),"source_transform":list(ds.transform)[:6],"grid_width":ds.width,"grid_height":ds.height,"valid_cells":len(features),"total_cells":ds.width*ds.height,"provenance":provenance,"limitation":"Native-grid research values, not health risk. Synthetic values must not be presented as observations."}}
    with output.open("x",encoding="utf-8") as f:json.dump(report,f,ensure_ascii=False,allow_nan=False)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");p.add_argument("output");a=p.parse_args()
    report=export_ndvi(a.input,a.output)
    print(json.dumps(report["chi"],ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
