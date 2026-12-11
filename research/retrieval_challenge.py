"""Harder editorial retrieval challenge; candidate retrieval is not answer generation."""
import argparse
import hashlib
import json
from pathlib import Path
from research.local_rag import ROOT,load_corpus
from research.hybrid_retrieval import HybridIndex,local_e5
from research.retrieval_benchmark import load_cases,metrics,aggregate

CATEGORIES={"direct","paraphrase","missing-local-data","unsupported-precision","underspecified","unsupported-forecast"}
POSITIVE={"direct","paraphrase"}
def summarize(rows):
    result=aggregate(rows)
    returned=[r["returned_precision"] for r in rows if r["returned_precision"] is not None]
    result["returned_precision"]=sum(returned)/len(returned) if returned else None
    result["top1_relevant_rate"]=sum(r["top1_relevant"] for r in rows if r["top1_relevant"] is not None)/result["positive_cases"] if result["positive_cases"] else None
    result["candidate_return_rate"]=sum(bool(r["ranking"]) for r in rows)/len(rows) if rows else None
    return result

def challenge(corpus,cases,k=3,embed=None,threshold=None):
    index=HybridIndex(corpus,embed)
    groups={}
    for c in cases:
        category=c.get("category")
        if category not in CATEGORIES or bool(c["relevant"])!=(category in POSITIVE):
            raise ValueError("Invalid challenge category/labels")
        truth=set(c["relevant"])
        for method,ranking in index.rank(c["query"],c["topic"],threshold=threshold,k=k).items():
            if ranking is None:continue
            hits=sum(i in truth for i in ranking)
            groups.setdefault(method,[]).append({"id":c["id"],"language":c["language"],"category":category,"ranking":ranking,
                **metrics(ranking,c["relevant"],k),
                "returned_precision":hits/len(ranking) if ranking else None,
                "top1_relevant":bool(ranking and ranking[0] in truth) if truth else None})
    return {method:{"overall":summarize(rows),"by_language":{lang:summarize([r for r in rows if r["language"]==lang]) for lang in ("ar","en")},
        "by_category":{cat:summarize([r for r in rows if r["category"]==cat]) for cat in sorted(CATEGORIES)},
        "cases":rows} for method,rows in groups.items()}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--model-dir");p.add_argument("--threshold",type=float)
    p.add_argument("--k",type=int,choices=range(1,6),default=3);p.add_argument("--output");a=p.parse_args()
    if bool(a.model_dir)!=(a.threshold is not None):p.error("Model directory and threshold required together")
    corpus=load_corpus(ROOT/"research/data/evidence-operator-v3.json")
    cases,fingerprint=load_cases(corpus,ROOT/"research/data/retrieval-challenge-v1.json")
    report={"schema":"chi.retrieval-challenge.v1","index_version":corpus["version"],
        "index_sha256":hashlib.sha256(json.dumps(corpus,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest(),
        "benchmark_sha256":fingerprint,"k":a.k,"experimental_threshold":a.threshold,
        "methods":challenge(corpus,cases,a.k,local_e5(a.model_dir) if a.model_dir else None,a.threshold),
        "limitations":"Editorial challenge, not independently labeled. Negative cases have no sufficient source in this corpus; returned candidates are not answers. No clinical or scientific validation."}
    data=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(data+"\n")
    else:print(data)
if __name__=="__main__":main()
