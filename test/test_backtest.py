import unittest
from copy import deepcopy
from research.backtest import evaluate

def fixture():
    def obs(t,a,v):return {"site_id":"site","valid_time":t,"available_at":a,"value":v}
    def fc(m,i,t,v):return {"site_id":"site","model":m,"initialization":i,"available_at":i,"valid_time":t,"value":v}
    a,b,c="2026-01-01T00:00:00Z","2026-01-02T00:00:00Z","2026-01-03T00:00:00Z"
    return {"schema":"chi.backtest-input.v1","mode":"synthetic","variable":"temperature_2m","units":"C","site":{"id":"site","spatial_support":"synthetic point"},"reference":{"type":"synthetic","source":"fixture","version":"1"},"models":[{"id":m,"source":"fixture","version":"1"} for m in ("A","B")],"lead_hours":24,"start":b,"end":"2026-01-04T00:00:00Z","as_of":"2026-01-05T00:00:00Z","observations":[obs(a,a,10),obs(b,b,12),obs(c,c,14)],"forecasts":[fc("A",a,b,11),fc("B",a,b,14),fc("A",b,c,14)]}
class BacktestTests(unittest.TestCase):
    def test_matched_and_coverage(self):
        r=evaluate(fixture())
        self.assertEqual((r["reference_count"],r["common_count"],r["baseline_count"]),(2,1,1))
        a,b=r["results"]
        self.assertEqual(a["coverage"],1)
        self.assertEqual(b["coverage"],.5)
        self.assertEqual(a["individual"]["mae"],.5)
        self.assertEqual(a["common"]["mae"],1)
        self.assertEqual(b["common"]["bias"],2)
        self.assertEqual(r["persistence"]["mae"],2)
    def test_no_future_or_duplicate(self):
        for key,value in (("available_at","2026-01-02T00:00:00Z"),("initialization","2026-01-01T01:00:00Z"),("site_id","elsewhere"),("value",float("nan"))):
            d=fixture();d["forecasts"][0][key]=value
            with self.assertRaises(ValueError):evaluate(d)
        d=fixture();d["forecasts"].append(deepcopy(d["forecasts"][0]))
        with self.assertRaises(ValueError):evaluate(d)
    def test_persistence_not_available_at_initialization(self):
        d=fixture();d["observations"][0]["available_at"]="2026-01-01T01:00:00Z"
        r=evaluate(d);self.assertEqual(r["baseline_count"],0);self.assertIsNone(r["persistence"]["mae"])
    def test_empty_common(self):
        d=fixture();d["forecasts"][1]["value"]=None
        r=evaluate(d);self.assertEqual(r["common_count"],0);self.assertIsNone(r["results"][0]["common"]["rmse"])
if __name__=="__main__":unittest.main()
