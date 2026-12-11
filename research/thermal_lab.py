"""Offline thermal environmental indices; not an individual assessment."""
import argparse
import json
import math
from pythermalcomfort.models import utci, wbgt

def finite(v):
    return isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v)

def calculate(document):
    if not isinstance(document,dict) or document.get("mode") not in ("synthetic","research-input"):
        raise ValueError("Explicit data mode required")
    if not isinstance(document.get("source"),str) or not document["source"].strip():
        raise ValueError("Source required")
    result={"schema":"chi.thermal-research.v1","mode":document["mode"],"source":document["source"],"units":"C","method_version":"pythermalcomfort 4.8.1","utci":None,"wbgt":None,"limitations":"Environmental indices only; not personal risk, diagnosis, work clearance or public warning."}
    u=document.get("utci")
    if isinstance(u,dict):
        t,r,v,h=(u.get(k) for k in ("air_c","mean_radiant_c","wind_10m_ms","relative_humidity_pct"))
        if all(finite(x) for x in (t,r,v,h)) and -50<=t<=50 and -30<=r-t<=70 and .5<=v<=17 and 0<=h<=100:
            value=float(utci(tdb=t,tr=r,v=v,rh=h,limit_inputs=True,round_output=False).utci)
            if math.isfinite(value):
                result["utci"]=value
    w=document.get("wbgt")
    if isinstance(w,dict):
        wet,globe,dry,solar=(w.get(k) for k in ("natural_wet_bulb_c","globe_c","air_c","direct_solar"))
        # Conservative input bounds are product guards, not ISO validity certification.
        if type(solar) is bool and all(finite(x) and -50<=x<=80 for x in (wet,globe)) and (not solar or finite(dry) and -50<=dry<=80):
            value=float(wbgt(twb=wet,tg=globe,tdb=dry if solar else None,with_solar_load=solar,round_output=False).wbgt)
            if math.isfinite(value):
                result["wbgt"]=value
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_json")
    args=p.parse_args()
    with open(args.input_json,encoding="utf-8") as f:
        d=json.load(f)
    print(json.dumps(calculate(d),allow_nan=False,indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()
