import unittest
from datetime import datetime,timedelta,timezone
from research.calibration import calibrate
from research.backtest import evaluate

def fixture():
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    stamp=lambda t:t.strftime("%Y-%m-%dT%H:%M:%SZ")
    observations=[];forecasts=[]
    for i in range(80):
        t=start+timedelta(hours=i);issue=t-timedelta(hours=3)
        observed=10+i%12
        observations.append({"site_id":"site","valid_time":stamp(t),"available_at":stamp(t),"value":observed})
        for model in ("A","B"):
            forecasts.append({"site_id":"site","model":model,"initialization":stamp(issue),"available_at":stamp(issue+timedelta(minutes=30)),"valid_time":stamp(t),"value":observed+2 if model=="A" else observed*2})
    return {"schema":"chi.backtest-input.v1","mode":"synthetic","variable":"temperature_2m","units":"C","site":{"id":"site","spatial_support":"synthetic point"},"reference":{"type":"synthetic","source":"fixture","version":"1"},"models":[{"id":m,"source":"fixture","version":"1"} for m in ("A","B")],"lead_hours":3,"start":stamp(start),"end":stamp(start+timedelta(hours=80)),"as_of":stamp(start+timedelta(hours=81)),"observations":observations,"forecasts":forecasts},stamp(start+timedelta(hours=40))
class CalibrationTests(unittest.TestCase):
    def test_exact_correction(self):
        d,f=fixture();r=calibrate(d,f)
        self.assertEqual(r["training_reference_count"],40)
        self.assertEqual(r["common_test_count"],37)
        a,b=r["results"]
        self.assertEqual(a["raw"]["mae"],2)
        self.assertEqual(a["bias_corrected"]["mae"],0)
        self.assertAlmostEqual(b["coefficients"]["slope"],.5)
        self.assertAlmostEqual(b["linear"]["rmse"],0)
    def test_late_training_label_and_holdout_independence(self):
        d,f=fixture();d["observations"][0]["available_at"]="2026-01-03T00:00:00Z"
        first=calibrate(d,f)
        self.assertEqual(first["training_reference_count"],39)
        d["observations"][-1]["value"]=60
        second=calibrate(d,f)
        self.assertEqual(first["results"][0]["coefficients"],second["results"][0]["coefficients"])
        self.assertNotEqual(first["results"][0]["raw"]["mae"],second["results"][0]["raw"]["mae"])
    def test_common_and_constant_model(self):
        d,f=fixture()
        for row in d["forecasts"]:
            if row["model"]=="B":row["value"]=20
        d["forecasts"][-1]["value"]=None
        r=calibrate(d,f)
        self.assertEqual(r["common_test_count"],36)
        self.assertIsNone(r["results"][1]["linear"])
        self.assertEqual(r["results"][0]["raw"]["pairs"],36)
    def test_insufficient_data(self):
        d,f=fixture()
        with self.assertRaises(ValueError):calibrate(d,"2026-01-01T02:00:00Z")
if __name__=="__main__":unittest.main()
