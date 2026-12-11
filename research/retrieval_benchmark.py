"""Evaluate fixed editorial relevance labels; no independent or clinical validation."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from research.local_rag import ROOT,load_corpus,TOPICS,unique
from research.hybrid_retrieval import HybridIndex,local_e5

def load_cases(corpus,path=ROOT/"research/data/retrieval_cases.json"):
    with Path(path).open("rb") as f:raw=f.read(128001)
    if len(raw)>128000:raise ValueError("Oversized benchmark")
    d=json.loads(raw,object_pairs_hook=unique)
    if d.get("schema")!="chi.retrieval-benchmark.v1" or d.get("index_version")!=corpus["version"]:raise ValueError("Benchmark/corpus version mismatch")
    cases=d.get("cases")
    if not isinstance(cases,list) or not 1<=len(cases)<=200:raise ValueError("Invalid benchmark")
    entries={e["id"]:e["topic"] for e in corpus["entries"]};seen=set()
    for c in cases:
        if not isinstance(c,dict) or not isinstance(c.get("id"),str) or c["id"] in seen or c.get("topic") not in TOPICS or c.get("language") not in ("en","ar") or not isinstance(c.get("query"),str) or not 1<=len(c["query"])<=160 or not isinstance(c.get("relevant"),list):raise ValueError("Invalid case")
        if len(set(c["relevant"]))!=len(c["relevant"]) or any(entries.get(i)!=c["topic"] for i in c["relevant"]):raise ValueError("Invalid relevance labels")
        seen.add(c["id"])
    return cases,hashlib.sha256(raw).hexdigest()
def metrics(ranking,relevant,k):
    top=ranking[:k];truth=set(relevant);hits=sum(i in truth for i in top)
    return {"precision_at_k":hits/k,"recall_at_k":hits/len(truth) if truth else None,
      "reciprocal_rank":next((1/i for i,v in enumerate(top,1) if v in truth),0) if truth else None,
      "no_match_false_positive":bool(top) if not truth else None}
def aggregate(rows):
    def mean(name):
        values=[r[name] for r in rows if r[name] is not None]
        return math.fsum(values)/len(values) if values else None
    return {"cases":len(rows),"positive_cases":sum(r["recall_at_k"] is not None for r in rows),"negative_cases":sum(r["no_match_false_positive"] is not None for r in rows),"precision_at_k":mean("precision_at_k"),"recall_at_k":mean("recall_at_k"),"mrr_at_k":mean("reciprocal_rank"),"no_match_false_positive_rate":mean("no_match_false_positive")}
def evaluate(index,cases,k=3,threshold=None):
    methods={"bm25":[],"semantic":[],"hybrid":[]}
    for c in cases:
        for method,ranking in index.rank(c["query"],c["topic"],threshold=threshold,k=k).items():
            if ranking is not None:methods[method].append({"id":c["id"],"language":c["language"],"ranking":ranking,**metrics(ranking,c["relevant"],k)})
    return {m:{"overall":aggregate(rows),"by_language":{lang:aggregate([r for r in rows if r["language"]==lang]) for lang in ("en","ar")},"cases":rows} for m,rows in methods.items() if rows}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--model-dir");p.add_argument("--threshold",type=float);p.add_argument("--output")
    p.add_argument("--k",type=int,choices=range(1,6),default=3);a=p.parse_args()
    if bool(a.model_dir)!=(a.threshold is not None):p.error("Model directory and experimental threshold required together")
    corpus=load_corpus();cases,fingerprint=load_cases(corpus)
    result={"schema":"chi.retrieval-evaluation.v1","index_version":corpus["version"],"benchmark_sha256":fingerprint,"k":a.k,"experimental_threshold":a.threshold,"methods":evaluate(HybridIndex(corpus,local_e5(a.model_dir) if a.model_dir else None),cases,a.k,a.threshold),"limitations":"Small editorial development set, not an independent benchmark. Precision denominator is k, including unfilled slots; recall/MRR use positive cases; false-positive rate uses negative cases."}
    data=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(data+"\n")
    else:print(data)
if __name__=="__main__":main()
