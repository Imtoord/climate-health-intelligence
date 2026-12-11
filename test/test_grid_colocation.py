import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from research.grid_colocation import colocate
from research.landsat_temperature import surface_temperature

class ColocationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.transform=from_origin(30,28,.001,.001)
        self.scene="synthetic-scene"
        self.day="2026-01-01"
    def raster(self,name,values,dtype,nodata=None,transform=None):
        path=self.root/(name+".tif")
        arr=np.asarray(values,dtype=dtype)
        with rasterio.open(path,"w",driver="GTiff",width=arr.shape[1],height=arr.shape[0],count=1,dtype=dtype,crs="EPSG:4326",transform=transform or self.transform,nodata=nodata) as ds:
            ds.write(arr,1)
        return path
    def source(self,units,period,**extra):
        return dict(dataset="fixture",version="1",license="synthetic",units=units,period=period,**extra)
    def write(self,name,obj):
        p=self.root/name;p.write_text(json.dumps(obj),encoding="utf-8");return p
    def setup_scene(self):
        st=self.raster("st",[[44947,46000],[47000,48000]],"uint16")
        qa=self.raster("qa",[[0,8],[0,0]],"uint16")
        unc=self.raster("unc",[[100,100],[100,100]],"int16")
        upstream=self.write("lst.json",dict(mode="synthetic",product="Landsat 8/9 Collection 2 Level 2",processing_level="L2SP",sources={k:self.source(u,self.day,scene_id=self.scene) for k,u in (("st_b10","raw DN"),("qa_pixel","bitmask"),("st_qa","raw DN"))}))
        lst=self.root/"lst.tif";surface_temperature(st,qa,unc,upstream,lst,3)
        metadata=dict(mode="synthetic",sources={"population":self.source("people per cell","2026",reference_year=2026),"surface_temperature":self.source("degC",self.day,scene_id=self.scene)})
        return lst,metadata
    def test_overlap_accounting(self):
        lst,m=self.setup_scene()
        pop=self.raster("pop",[[10,20],[-9999,30]],"float32",-9999)
        r=colocate(pop,lst,self.write("meta.json",m))
        self.assertEqual(r["known_population_cells"],3)
        self.assertEqual(r["valid_surface_cells"],3)
        self.assertEqual(r["common_cells"],2)
        self.assertEqual(r["known_population"],60)
        self.assertEqual(r["covered_population"],40)
        self.assertEqual(r["uncovered_known_population"],20)
        self.assertAlmostEqual(r["known_population_coverage"],2/3)
        a=44947*.00341802+149-273.15
        b=48000*.00341802+149-273.15
        self.assertAlmostEqual(r["population_weighted_surface_mean_c"],(a*10+b*30)/40,places=4)
    def test_zero_population(self):
        lst,m=self.setup_scene()
        p=self.raster("zero",[[0,0],[0,0]],"float32")
        r=colocate(p,lst,self.write("meta.json",m))
        self.assertEqual(r["common_cells"],3)
        self.assertIsNone(r["known_population_coverage"])
        self.assertIsNone(r["population_weighted_surface_mean_c"])
        self.assertIsNotNone(r["common_cell_mean_c"])
    def test_invalid_grid_year_and_scene(self):
        lst,m=self.setup_scene()
        p=self.raster("pop",[[1,2],[3,4]],"float32")
        shifted=self.raster("shifted",[[1,2],[3,4]],"float32",transform=from_origin(31,28,.001,.001))
        with self.assertRaises(ValueError):colocate(shifted,lst,self.write("meta.json",m))
        m["sources"]["population"].update(reference_year=2025,period="2025")
        with self.assertRaises(ValueError):colocate(p,lst,self.write("meta.json",m))
        m["sources"]["population"].update(reference_year=2026,period="2026")
        m["sources"]["surface_temperature"]["scene_id"]="different"
        with self.assertRaises(ValueError):colocate(p,lst,self.write("meta.json",m))
    def test_negative_or_scaled_counts(self):
        lst,m=self.setup_scene();meta=self.write("meta.json",m)
        p=self.raster("negative",[[1,-1],[3,4]],"float32")
        with self.assertRaises(ValueError):colocate(p,lst,meta)
        p=self.raster("scaled",[[1,2],[3,4]],"float32")
        with rasterio.open(p,"r+") as ds:ds.scales=(2,)
        with self.assertRaises(ValueError):colocate(p,lst,meta)
if __name__=="__main__":unittest.main()
