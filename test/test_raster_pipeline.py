import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from research.raster_pipeline import ndvi_raster,exposure_raster

class RasterTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def raster(self,name,values,shift=0):
        p=self.root/(name+".tif")
        with rasterio.open(p,"w",driver="GTiff",width=2,height=2,count=1,dtype="float32",crs="EPSG:4326",transform=from_origin(1+shift,2,.01,.01),nodata=-9999) as ds:
            ds.write(np.array(values,dtype="float32"),1)
        return p
    def metadata(self,fields):
        p=self.root/"manifest.json"
        p.write_text(json.dumps({"mode":"synthetic","sources":{k:{"dataset":"fixture","version":"1","license":"test","period":"2027-01-01","units":v} for k,v in fields.items()}}))
        return p
    def test_ndvi_quality_and_nodata(self):
        r=self.raster("red",[[.2,.2],[0,-9999]])
        n=self.raster("nir",[[.6,.6],[0,.2]])
        q=self.raster("quality",[[1,0],[1,1]])
        m=self.metadata({"red":"reflectance","nir":"reflectance","quality":"valid=1"})
        out=self.root/"ndvi.tif"
        result=ndvi_raster(r,n,q,m,out)
        self.assertEqual(result["valid_cells"],1)
        self.assertAlmostEqual(result["mean"],.5,places=5)
        with rasterio.open(out) as ds:
            self.assertEqual(ds.read(1,masked=True).count(),1)
            self.assertEqual(ds.tags()["mode"],"synthetic")
        with self.assertRaises(ValueError):ndvi_raster(r,n,q,m,out)
    def test_exposure_coverage_and_zero(self):
        pop=self.raster("pop",[[100,50],[0,-9999]])
        hazard=self.raster("hazard",[[40,-9999],[30,90]])
        m=self.metadata({"population":"people per cell","hazard":"C"})
        result=exposure_raster(pop,hazard,m,35,"C")
        self.assertEqual(result["estimated_exposed_population"],100)
        self.assertAlmostEqual(result["population_coverage"],2/3)
        self.assertEqual(result["missing_hazard_cells"],1)
        shifted=self.raster("shifted",[[40,20],[30,90]],shift=1)
        with self.assertRaises(ValueError):exposure_raster(pop,shifted,m,35,"C")
        with self.assertRaises(ValueError):exposure_raster(pop,hazard,m,35,"F")
if __name__=="__main__":
    unittest.main()
