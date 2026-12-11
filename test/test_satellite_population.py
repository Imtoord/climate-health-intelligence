import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from research.landsat_temperature import surface_temperature
from research.population_grid import aggregate_population

class SatellitePopulationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.transform=from_origin(30,28,.001,.001)
    def raster(self,name,data,dtype,nodata=None,transform=None):
        p=self.root/(name+".tif")
        a=np.asarray(data,dtype=dtype)
        with rasterio.open(p,"w",driver="GTiff",width=a.shape[1],height=a.shape[0],count=1,dtype=dtype,crs="EPSG:4326",transform=transform or self.transform,nodata=nodata) as ds:ds.write(a,1)
        return p
    def manifest(self,units,**extra):
        p=self.root/"manifest.json"
        p.write_text(json.dumps({"mode":"synthetic","sources":{k:{"dataset":"fixture","version":"1","license":"synthetic","period":"2026-01-01","units":v,"scene_id":"fixture-scene"} for k,v in units.items()},**extra}))
        return p
    def test_lst_scaling_mask_uncertainty(self):
        st=self.raster("st",[[44947,44947,0],[44947,44947,44947]],"uint16",0)
        qa=self.raster("qa",[[0,8,0],[128,0,0]],"uint16")
        unc=self.raster("unc",[[100,100,100],[100,301,-9999]],"int16",-9999)
        m=self.manifest({"st_b10":"raw DN","qa_pixel":"bitmask","st_qa":"raw DN"},product="Landsat 8/9 Collection 2 Level 2",processing_level="L2SP")
        out=self.root/"lst.tif"
        r=surface_temperature(st,qa,unc,m,out,3)
        self.assertEqual(r["valid_cells"],1)
        self.assertAlmostEqual(r["mean_c"],44947*.00341802+149-273.15,places=4)
        self.assertEqual(r["mean_reported_uncertainty_k"],1)
        with rasterio.open(out) as ds:
            self.assertEqual(ds.read(1,masked=True).count(),1)
            self.assertEqual(ds.tags()["units"],"degC")
        d=json.loads(m.read_text());d["processing_level"]="L2SR";m.write_text(json.dumps(d))
        with self.assertRaises(ValueError):surface_temperature(st,qa,unc,m,self.root/"bad.tif",3)
    def test_lst_alignment_and_provenance(self):
        st=self.raster("st",[[44947]],"uint16")
        qa=self.raster("qa",[[0]],"uint16",transform=from_origin(31,28,.001,.001))
        unc=self.raster("unc",[[100]],"int16")
        m=self.manifest({"st_b10":"raw DN","qa_pixel":"bitmask","st_qa":"raw DN"},product="Landsat 8/9 Collection 2 Level 2",processing_level="L2SP")
        with self.assertRaises(ValueError):surface_temperature(st,qa,unc,m,self.root/"bad.tif",3)
    def test_population_conservation(self):
        p=self.raster("population",[[1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16]],"float32")
        m=self.manifest({"population":"people per cell"})
        out=self.root/"agg.tif"
        r=aggregate_population(p,m,out,2)
        self.assertEqual(r["known_input_population"],136)
        self.assertEqual(r["output_population"],136)
        self.assertEqual(r["complete_output_cells"],4)
        with rasterio.open(out) as ds:
            np.testing.assert_array_equal(ds.read(1),[[14,22],[46,54]])
            self.assertAlmostEqual(ds.transform.a,.002)
    def test_population_missing_not_zero(self):
        p=self.raster("pop",[[1,2,3,4],[5,-9999,7,8]],"float32",-9999)
        m=self.manifest({"population":"people per cell"})
        out=self.root/"agg.tif"
        r=aggregate_population(p,m,out,2)
        self.assertEqual(r["known_input_population"],30)
        self.assertEqual(r["output_population"],22)
        self.assertEqual(r["known_population_in_incomplete_blocks"],8)
        self.assertEqual(r["missing_input_cells"],1)
        with rasterio.open(out) as ds:self.assertEqual(ds.read(1,masked=True).count(),1)
        with self.assertRaises(ValueError):aggregate_population(p,m,self.root/"bad.tif",3)

if __name__=="__main__":unittest.main()
