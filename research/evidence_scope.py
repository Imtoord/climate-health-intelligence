"""Explicit research scope contract; not an automatic answerability classifier."""
import argparse
import hashlib
import json
from pathlib import Path
from research.local_rag import ROOT, TOPICS, load_corpus, retrieve, validate, unique

DATA_MODES={
    "local-observation":("verified-observations","location","valid-time","units","provenance"),
    "forecast-evaluation":("forecast-runs","reference-observations","location","evaluation-period","lead-time"),
    "institution-facts":("authorized-institution-records","record-date","human-review"),
    "individual-or-official-decision":("qualified-human-review","authorized-workflow"),
}
MODES=("discovery","curated-reference",*DATA_MODES)
SOURCE_FIELDS=("id","topic","publisher","title","summary","limitations","reviewed","url")
def source_record(entry):
    return {k:entry[k] for k in SOURCE_FIELDS}
def scope(corpus,request):
    validate(corpus)
    if not isinstance(request,dict) or request.get("schema")!="chi.research-request.v1":
        raise ValueError("Invalid research request")
    mode=request.get("mode");topic=request.get("topic");lang=request.get("language")
    if mode not in MODES or topic not in TOPICS or lang not in ("en","ar"):
        raise ValueError("Invalid research scope")
    if request.get("index_version")!=corpus["version"]:
        raise ValueError("Evidence version mismatch")
    base={"schema":"chi.evidence-scope.v1","index_version":corpus["version"],
          "index_sha256":hashlib.sha256(json.dumps(corpus,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest(),
          "mode":mode,"topic":topic,"language":lang,"review_status":"human-review-required",
          "answer_generated":False,"candidate_ids":[],"sources":[],"required_inputs":[]}
    common={"schema","mode","topic","language","index_version"}
    if mode=="discovery":
        if set(request)!=common|{"query"}:raise ValueError("Invalid discovery fields")
        hits=retrieve(corpus,request["query"],topic)
        return {**base,"status":"related-candidates-only" if hits else "no-match",
                "candidate_ids":[e["id"] for e in hits],"reason":"lexical-relevance-is-not-answer-sufficiency"}
    if mode=="curated-reference":
        if set(request)!=common|{"source_id"} or not isinstance(request["source_id"],str):
            raise ValueError("Invalid reference fields")
        hits=[e for e in corpus["entries"] if e["id"]==request["source_id"] and e["topic"]==topic]
        if not hits:return {**base,"status":"abstained","reason":"reference-not-found-in-topic"}
        return {**base,"status":"curated-reference-only","sources":[source_record(hits[0])],
                "reason":"stored-summary-not-an-answer-to-an-arbitrary-question"}
    if set(request)!=common:raise ValueError("Data-dependent requests cannot supply unverified evidence")
    return {**base,"status":"abstained","required_inputs":list(DATA_MODES[mode]),
            "reason":"verified-data-or-authorized-review-unavailable"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--request",required=True)
    p.add_argument("--corpus",default=str(ROOT/"research/data/evidence-operator-v3.json"))
    p.add_argument("--output")
    a=p.parse_args()
    with Path(a.request).open("rb") as f:raw=f.read(8193)
    if len(raw)>8192:raise ValueError("Oversized request")
    result=json.dumps(scope(load_corpus(a.corpus),json.loads(raw,object_pairs_hook=unique)),ensure_ascii=False,indent=2,allow_nan=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(result+"\n")
    else:print(result)
if __name__=="__main__":main()
