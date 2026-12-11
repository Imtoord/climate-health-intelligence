import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from research.landsat_lab import landsat_ndvi
from research.raster_export import export_ndvi

class LandsatTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def raster(self,name,values,shift=0):
        p=self.root/(name+".tif")
        with rasterio.open(p,"w",driver="GTiff",width=2,height=2,count=1,dtype="uint16",crs="EPSG:32636",transform=from_origin(500000+shift,3000000,30,30)) as d:
            d.write(np.array(values,dtype="uint16"),1)
        return p
    def inputs(self):
        paths=[self.raster("red",[[10000,10000],[10000,0]]),self.raster("nir",[[20000,20000],[20000,20000]]),self.raster("qa",[[0,8],[0,0]]),self.raster("sat",[[0,0],[16,0]])]
        m=self.root/"manifest.json"
        m.write_text(json.dumps({"mode":"synthetic","product":"Landsat 8/9 Collection 2 Level 2","sources":{k:{"dataset":"fixture","version":"1","license":"test","period":"2026-01-01","scene_id":"fixture-scene","units":u} for k,u in (("red","raw DN"),("nir","raw DN"),("qa_pixel","bitmask"),("qa_radsat","bitmask"))}}))
        return paths,m
    def test_quality_and_export(self):
        paths,m=self.inputs();out=self.root/"ndvi.tif"
        result=landsat_ndvi(*paths,m,out)
        self.assertEqual(result["valid_cells"],1)
        self.assertAlmostEqual(result["mean"],(.35-.075)/(.35+.075),places=5)
        geo=export_ndvi(out,self.root/"ndvi.geojson")
        self.assertEqual(geo["chi"]["mode"],"synthetic")
        self.assertEqual(len(geo["features"]),1)
        self.assertAlmostEqual(geo["features"][0]["geometry"]["coordinates"][0][0][0],33,places=4)
    def test_alignment(self):
        paths,m=self.inputs();paths[1]=self.raster("shifted",[[20000]*2]*2,shift=30)
        with self.assertRaises(ValueError):landsat_ndvi(*paths,m,self.root/"ndvi.tif")
if __name__=="__main__":unittest.main()
