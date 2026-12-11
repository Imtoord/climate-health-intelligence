import unittest
from research.scientific_core import ndvi, exposure, forecast_metrics

class ScientificTests(unittest.TestCase):
    def test_ndvi(self):
        self.assertAlmostEqual(ndvi(.6,.2), .5)
        self.assertIsNone(ndvi(0,0))
        self.assertIsNone(ndvi(-.1,.2))
        self.assertIsNone(ndvi(float("nan"),.2))
    def test_exposure_missing_data(self):
        result=exposure([{"id":"a","population":100,"hazard":30},{"id":"b","population":50,"hazard":None},{"id":"c","population":None,"hazard":40}],30)
        self.assertEqual(result["estimated_exposed_population"],100)
        self.assertAlmostEqual(result["population_coverage"],2/3)
        self.assertEqual(result["missing_population_cells"],1)
        self.assertIsNone(exposure([{"id":"a","population":10}],30)["estimated_exposed_population"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            exposure([{"id":"a"},{"id":"a"}],30)
    def test_metrics(self):
        result=forecast_metrics([(1,2),(4,2),(None,3)])
        self.assertEqual(result["pairs"],2)
        self.assertEqual(result["mae"],1.5)
        self.assertAlmostEqual(result["rmse"],2.5**.5)
        self.assertEqual(result["bias"],.5)
        self.assertIsNone(forecast_metrics([])["mae"])

if __name__=="__main__":
    unittest.main()
