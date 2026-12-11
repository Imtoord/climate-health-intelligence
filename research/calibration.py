"""Offline, frozen statistical temperature correction; no operational predictions."""
import argparse
import json
import math
from pathlib import Path
from datetime import timedelta
from research.backtest import evaluate, utc, require, MAX_BYTES
from research.scientific_core import forecast_metrics

MIN_TRAIN=30
MIN_TEST=10

def fit(pairs):
    n=len(pairs)
    require(n>=MIN_TRAIN,"Insufficient training pairs")
    x=math.fsum(a for a,b in pairs)/n
    y=math.fsum(b for a,b in pairs)/n
    bias=math.fsum(a-b for a,b in pairs)/n
    variance=math.fsum((a-x)**2 for a,b in pairs)
    slope=math.fsum((a-x)*(b-y) for a,b in pairs)/variance if variance>1e-9 else None
    return {"mean_bias":bias,"slope":slope,"intercept":y-slope*x if slope is not None else None}

def calibrate(document,freeze):
    validated=evaluate(document)
    cutoff=utc(freeze)
    start,end=utc(document["start"]),utc(document["end"])
    require(start<cutoff<end,"Freeze must lie inside evaluation interval")
    lead=timedelta(hours=document["lead_hours"])
    obs={utc(r["valid_time"]):(utc(r["available_at"]),r["value"]) for r in document["observations"]}
    fc={(r["model"],utc(r["valid_time"])):r["value"] for r in document["forecasts"]}
    ids=[m["id"] for m in validated["models"]]
    train_times=sorted(t for t,(a,v) in obs.items() if start<=t<cutoff and a<=cutoff and v is not None)
    # Test forecasts must have been initialized at or after the training freeze.
    # This leaves a gap of at least the fixed initialization lead.
    test_times=sorted(t for t,(a,v) in obs.items() if cutoff+lead<=t<end and v is not None)
    require(len(train_times)>=MIN_TRAIN and len(test_times)>=MIN_TEST,"Insufficient chronological samples")
    common=[t for t in test_times if all(fc.get((m,t)) is not None for m in ids)]
    require(len(common)>=MIN_TEST,"Insufficient common test cohort")
    results=[]
    for model in ids:
        training=[(fc[(model,t)],obs[t][1]) for t in train_times if fc.get((model,t)) is not None]
        coeff=fit(training)
        raw=[(fc[(model,t)],obs[t][1]) for t in common]
        corrected=[(x-coeff["mean_bias"],y) for x,y in raw]
        # No clipping or silent dropping of out-of-domain corrected predictions.
        linear=None
        if coeff["slope"] is not None:
            predictions=[(coeff["intercept"]+coeff["slope"]*x,y) for x,y in raw]
            linear=forecast_metrics(predictions)
        results.append({"model":model,"training_pairs":len(training),"test_coverage":sum(fc.get((model,t)) is not None for t in test_times)/len(test_times),"coefficients":coeff,"raw":forecast_metrics(raw),"bias_corrected":forecast_metrics(corrected),"linear":linear,"bias_out_of_domain":sum(not -100<=x<=80 for x,y in corrected),"linear_out_of_domain":sum(not -100<=x<=80 for x,y in predictions) if linear is not None else None})
    return {"schema":"chi.calibration-result.v1","mode":validated["mode"],"site":validated["site"],"reference":validated["reference"],"models":validated["models"],"variable":"temperature_2m","units":"C","lead_hours":validated["lead_hours"],"start":validated["start"],"end":validated["end"],"as_of":validated["as_of"],"training_freeze":freeze,"training_reference_count":len(train_times),"test_reference_count":len(test_times),"common_test_count":len(common),"results":results,"limitations":"Frozen retrospective experiment; operator-attested inputs, correlated samples, no uncertainty calibration or operational approval. No model automatically selected. Minimum sample counts are engineering guards, not evidence of statistical adequacy."}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");p.add_argument("--freeze",required=True);p.add_argument("--output");a=p.parse_args()
    with Path(a.input).open("rb") as f: raw=f.read(MAX_BYTES+1)
    require(len(raw)<=MAX_BYTES,"Input too large")
    report=json.dumps(calibrate(json.loads(raw),a.freeze),indent=2,allow_nan=False,ensure_ascii=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(report+"\n")
    else:print(report)
if __name__=="__main__":main()
