"""Operator-only model benchmark. Explicit local weights; no downloading or synthetic inference."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import math
import os
import platform
import statistics
import sys
import time
from pathlib import Path
from research.local_rag import ROOT,load_corpus
from research.hybrid_retrieval import HybridIndex,local_e5
from research.retrieval_benchmark import load_cases,metrics
from research.retrieval_challenge import summarize
from research.model_snapshot import fingerprint

def peak_rss_bytes():
    if sys.platform not in ("linux","darwin"):return None
    import resource
    value=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value*(1024 if sys.platform=="linux" else 1))

def latency(samples):
    ordered=sorted(samples)
    if not ordered:return None
    return {"count":len(ordered),"median_ms":statistics.median(ordered),
            "p95_ms":ordered[math.ceil(.95*len(ordered))-1],"max_ms":ordered[-1]}

def timed_rank(index,cases,k,threshold=None):
    groups={}
    durations=[]
    for case in cases:
        start=time.perf_counter()
        result=index.rank(case["query"],case["topic"],threshold=threshold,k=k)
        durations.append((time.perf_counter()-start)*1000)
        truth=set(case["relevant"])
        for method,ranking in result.items():
            if ranking is None:continue
            hits=sum(i in truth for i in ranking)
            groups.setdefault(method,[]).append({"id":case["id"],"language":case["language"],"ranking":ranking,
                **metrics(ranking,case["relevant"],k),
                "returned_precision":hits/len(ranking) if ranking else None,
                "top1_relevant":bool(ranking and ranking[0] in truth) if truth else None})
    return {"query_latency":latency(durations),"methods":{m:{"overall":summarize(rows),
        "by_language":{lang:summarize([r for r in rows if r["language"]==lang]) for lang in ("en","ar")},"cases":rows}
        for m,rows in groups.items()}}

def versions():
    result={}
    for name in ("sentence-transformers","transformers","torch","safetensors","tokenizers"):
        try:result[name]=metadata.version(name)
        except metadata.PackageNotFoundError:result[name]=None
    return result

def run(model_dir=None,threshold=None,k=3):
    if type(k) is not int or not 1<=k<=5:raise ValueError("Invalid k")
    if (model_dir is None)!=(threshold is None):raise ValueError("Model directory and threshold required together")
    if threshold is not None and (type(threshold) not in (float,int) or not math.isfinite(threshold) or not -1<=threshold<=1):raise ValueError("Invalid threshold")
    corpus=load_corpus(ROOT/"research/data/evidence-operator-v3.json")
    cases,case_sha=load_cases(corpus,ROOT/"research/data/retrieval-challenge-v1.json")
    start=time.perf_counter()
    baseline=HybridIndex(corpus)
    index_ms=(time.perf_counter()-start)*1000
    report={"schema":"chi.model-evaluation.v1","mode":"bm25-only","index_version":corpus["version"],
            "index_sha256":hashlib.sha256(json.dumps(corpus,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest(),
            "benchmark_sha256":case_sha,"k":k,"environment":{"python":platform.python_version(),
            "system":platform.system(),"machine":platform.machine(),"logical_cpus":os.cpu_count(),"packages":versions()},
            "baseline":{"index_ms":index_ms,**timed_rank(baseline,cases,k)},
            "semantic_experiment":None,"model":None,
            "limitations":"Editorial challenge; not independent validation. Cold timings are one process/run. Peak RSS is process lifetime, not model-only memory. Similarity is not scientific confidence."}
    if model_dir is not None:
        start=time.perf_counter()
        report["model"]=fingerprint(model_dir)
        audit_ms=(time.perf_counter()-start)*1000
        start=time.perf_counter()
        embed=local_e5(model_dir)
        load_ms=(time.perf_counter()-start)*1000
        start=time.perf_counter()
        index=HybridIndex(corpus,embed)
        dense_index_ms=(time.perf_counter()-start)*1000
        # Includes BM25, query embedding, semantic scoring and RRF, not separate dense-only timings.
        combined=timed_rank(index,cases,k,threshold)
        report["mode"]="local-e5-inference"
        report["semantic_experiment"]={"threshold":threshold,"device":"cpu","audit_ms":audit_ms,
            "model_load_ms":load_ms,"index_ms":dense_index_ms,"combined_rank":combined}
    report["peak_process_rss_bytes"]=peak_rss_bytes()
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-dir");p.add_argument("--threshold",type=float);p.add_argument("--k",type=int,choices=range(1,6),default=3);p.add_argument("--output")
    a=p.parse_args()
    if (a.model_dir is None)!=(a.threshold is None):p.error("Model directory and experimental threshold required together")
    result=json.dumps(run(a.model_dir,a.threshold,a.k),ensure_ascii=False,indent=2,allow_nan=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(result+"\n")
    else:print(result)
if __name__=="__main__":main()
