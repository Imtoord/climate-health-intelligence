"""Offline fixed-lead temperature forecast verification; source claims are operator-attested."""
import argparse
import bisect
import json
import math
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from research.scientific_core import forecast_metrics

MAX_BYTES=16*1024*1024
MAX_RECORDS=50000
MODEL_ID=re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
def require(ok,message):
    if not ok: raise ValueError(message)
def label(v):
    return isinstance(v,str) and 0<len(v.strip())<=200 and len(v)<=200
def utc(v):
    require(isinstance(v,str) and v.endswith("Z") and len(v)<=32,"UTC timestamp required")
    try: t=datetime.fromisoformat(v[:-1]+"+00:00")
    except ValueError: raise ValueError("Invalid UTC timestamp") from None
    require(t.utcoffset()==timedelta(0),"UTC required")
    return t
def hourly(t):
    require(t.minute==0 and t.second==0 and t.microsecond==0,"Hourly UTC grid required")
    return t
def temp(v):
    require(v is None or type(v) in (int,float) and math.isfinite(v) and -100<=v<=80,"Invalid Celsius value")
    return v
def records(v):
    require(isinstance(v,list) and len(v)<=MAX_RECORDS and all(isinstance(r,dict) for r in v),"Invalid or oversized records")
    return v
def evaluate(d):
    require(isinstance(d,dict) and d.get("schema")=="chi.backtest-input.v1","Invalid schema")
    require(d.get("mode") in ("synthetic","research-input") and d.get("variable")=="temperature_2m" and d.get("units")=="C","Explicit temperature mode and units required")
    site=d.get("site"); ref=d.get("reference")
    require(isinstance(site,dict) and label(site.get("id")) and label(site.get("spatial_support")),"Site and spatial support required")
    require(isinstance(ref,dict) and ref.get("type") in ("station","reanalysis","synthetic") and label(ref.get("source")) and label(ref.get("version")),"Reference provenance required")
    require((d["mode"]=="synthetic") == (ref["type"]=="synthetic"),"Synthetic mode mismatch")
    models=d.get("models")
    require(isinstance(models,list) and 1<=len(models)<=8 and all(isinstance(m,dict) and isinstance(m.get("id"),str) and MODEL_ID.fullmatch(m["id"]) and label(m.get("source")) and label(m.get("version")) for m in models),"Model provenance required")
    ids=[m["id"] for m in models];require(len(set(ids))==len(ids),"Duplicate model")
    lead=d.get("lead_hours");require(type(lead) is int and 1<=lead<=168,"Invalid lead")
    start,end,cutoff=map(utc,(d.get("start"),d.get("end"),d.get("as_of")))
    require(start<end<=cutoff and end-start<=timedelta(days=366),"Invalid closed evaluation interval")
    require(cutoff<=datetime.now(timezone.utc),"Evaluation as-of is in the future")
    step=timedelta(hours=lead)
    obs={}
    for r in records(d.get("observations")):
        require(r.get("site_id")==site["id"],"Observation site mismatch")
        t,a=utc(r.get("valid_time")),utc(r.get("available_at"))
        hourly(t)
        require(t<=a<=cutoff,"Invalid observation availability")
        require(t not in obs,"Duplicate observation")
        obs[t]=(a,temp(r.get("value")))
    fc={}
    for r in records(d.get("forecasts")):
        model=r.get("model")
        require(model in ids and r.get("site_id")==site["id"],"Forecast model/site mismatch")
        issue,available,valid=map(utc,(r.get("initialization"),r.get("available_at"),r.get("valid_time")))
        hourly(issue);hourly(valid)
        require(issue<=available<valid<=cutoff,"Forecast unavailable before target or future record")
        require(valid-issue==step,"Forecast lead mismatch")
        key=(model,valid)
        require(key not in fc,"Duplicate forecast at fixed lead")
        fc[key]=temp(r.get("value"))
    times=sorted(t for t,(a,v) in obs.items() if start<=t<end and v is not None)
    require(bool(times),"No valid reference observations in evaluation interval")
    require(len(times)<=8784,"Too many reference times")
    sorted_obs=sorted(obs)
    def persistence(t):
        init=t-step
        i=bisect.bisect_right(sorted_obs,init)-1
        while i>=0 and sorted_obs[i]>=init-timedelta(hours=24):
            a,v=obs[sorted_obs[i]]
            if a<=init and v is not None:return v
            i-=1
        return None
    common=[t for t in times if all(fc.get((m,t)) is not None for m in ids)]
    baseline={t:persistence(t) for t in common}
    baseline_times=[t for t in common if baseline[t] is not None]
    results=[]
    for m in ids:
        own=forecast_metrics([(fc.get((m,t)),obs[t][1]) for t in times])
        matched=forecast_metrics([(fc[(m,t)],obs[t][1]) for t in common])
        comparison=forecast_metrics([(fc[(m,t)],obs[t][1]) for t in baseline_times])
        results.append({"model":m,"coverage":own["pairs"]/len(times),"individual":own,"common":matched,"baseline_matched":comparison})
    base=forecast_metrics([(baseline[t],obs[t][1]) for t in baseline_times])
    return {"schema":"chi.backtest-result.v1","mode":d["mode"],"variable":d["variable"],"units":"C","site":{"id":site["id"],"spatial_support":site["spatial_support"]},"reference":{k:ref[k] for k in ("type","source","version")},"models":[{k:m[k] for k in ("id","source","version")} for m in models],"lead_hours":lead,"start":d["start"],"end":d["end"],"as_of":d["as_of"],"reference_count":len(times),"common_count":len(common),"baseline_count":len(baseline_times),"persistence":base,"results":results,"limitations":"Retrospective supplied data only; source and spatial/time support not independently verified. Fixed initialization lead is not publication lead. Complete-case comparison can be selection-biased. No trained model or calibrated confidence."}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");p.add_argument("--output");a=p.parse_args()
    path=Path(a.input)
    with path.open("rb") as f: raw=f.read(MAX_BYTES+1)
    require(len(raw)<=MAX_BYTES,"Input too large")
    report=evaluate(json.loads(raw))
    out=json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(out+"\n")
    else: print(out)
if __name__=="__main__":main()
