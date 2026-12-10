import unittest
from research.thermal_lab import calculate

class ThermalTests(unittest.TestCase):
    def doc(self,**kwargs):
        return {"mode":"synthetic","source":"Published library reference case",**kwargs}
    def test_utci_reference(self):
        r=calculate(self.doc(utci={"air_c":25,"mean_radiant_c":25,"wind_10m_ms":1,"relative_humidity_pct":50}))
        self.assertAlmostEqual(r["utci"],24.6,delta=.1)
        self.assertIsNone(r["wbgt"])
    def test_wbgt_reference(self):
        w={"natural_wet_bulb_c":25,"globe_c":32,"direct_solar":False}
        self.assertAlmostEqual(calculate(self.doc(wbgt=w))["wbgt"],27.1,places=4)
        w.update(direct_solar=True,air_c=20)
        self.assertAlmostEqual(calculate(self.doc(wbgt=w))["wbgt"],25.9,places=4)
    def test_missing_and_invalid(self):
        self.assertIsNone(calculate(self.doc(utci={"air_c":25,"relative_humidity_pct":50}))["utci"])
        self.assertIsNone(calculate(self.doc(utci={"air_c":25,"mean_radiant_c":25,"wind_10m_ms":.1,"relative_humidity_pct":50}))["utci"])
        self.assertIsNone(calculate(self.doc(wbgt={"natural_wet_bulb_c":25,"globe_c":32,"direct_solar":True}))["wbgt"])
        self.assertIsNone(calculate(self.doc(wbgt={"natural_wet_bulb_c":25,"globe_c":32}))["wbgt"])
        with self.assertRaises(ValueError): calculate({})
if __name__=="__main__":
    unittest.main()
