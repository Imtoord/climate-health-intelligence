"""Experimental operator-only hybrid retrieval; candidate relevance is not evidence validity."""
import argparse
import json
import math
from pathlib import Path
from research.local_rag import load_corpus, retrieve, validate, TOPICS, tokens, unique

DIM=384
def vector(v):
    if not isinstance(v,(list,tuple)) or len(v)!=DIM or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e6 for x in v):
        raise ValueError("Invalid embedding")
    norm=math.sqrt(math.fsum(x*x for x in v))
    if norm<=1e-12:raise ValueError("Zero embedding")
    return [x/norm for x in v]

def rrf(*rankings,k=60,limit=5):
    if type(k) is not int or k<1 or type(limit) is not int or not 1<=limit<=5:raise ValueError("Invalid fusion configuration")
    scores={}
    for ranking in rankings:
        if len(set(ranking))!=len(ranking) or any(not isinstance(i,str) for i in ranking):raise ValueError("Invalid ranking")
        for rank,i in enumerate(ranking,1):scores[i]=scores.get(i,0)+1/(k+rank)
    return sorted(scores,key=lambda i:(-scores[i],i))[:limit]

def passages(e):
    return ["passage: "+" ".join((e["title"][lang],e["summary"][lang],e["limitations"][lang])) for lang in ("en","ar")]

class HybridIndex:
    def __init__(self,corpus,embed=None):
        self.corpus=validate(corpus)
        self.embed=embed
        self.entries={e["id"]:e for e in corpus["entries"]}
        self.vectors={}
        if embed is not None:
            inputs=[p for e in self.entries.values() for p in passages(e)]
            raw=embed(inputs)
            if len(raw)!=len(inputs):raise ValueError("Embedding count mismatch")
            values=[vector(v) for v in raw]
            self.vectors={i:values[j*2:j*2+2] for j,i in enumerate(self.entries)}
    def rank(self,query,topic,*,threshold=None,k=5):
        if type(k) is not int or not 1<=k<=5:raise ValueError("Invalid result limit")
        lexical=[e["id"] for e in retrieve(self.corpus,query,topic,k)]
        if self.embed is None:
            if threshold is not None:raise ValueError("No semantic adapter")
            return {"bm25":lexical,"semantic":None,"hybrid":None}
        if type(threshold) not in (int,float) or not math.isfinite(threshold) or not -1<=threshold<=1:raise ValueError("Explicit experimental cosine threshold required")
        if not tokens(query):return {"bm25":lexical,"semantic":[],"hybrid":[]}
        qraw=self.embed(["query: "+query])
        if len(qraw)!=1:raise ValueError("Query embedding count mismatch")
        q=vector(qraw[0])
        scores={i:max(max(-1,min(1,math.fsum(a*b for a,b in zip(q,v)))) for v in vs) for i,vs in self.vectors.items() if self.entries[i]["topic"]==topic}
        semantic=sorted((i for i in scores if scores[i]>=threshold),key=lambda i:(-scores[i],i))[:k]
        return {"bm25":lexical,"semantic":semantic,"hybrid":rrf(lexical,semantic,limit=k)}

def local_e5(directory):
    # Operator must verify provenance/digest and provide an already installed trusted model.
    # No auto-download or remote model code; require safetensors.
    path=Path(directory).resolve()
    if not path.is_dir() or not (path/"model.safetensors").is_file():raise ValueError("Trusted local safetensors directory required")
    import os
    os.environ["HF_HUB_OFFLINE"]="1"
    os.environ["TRANSFORMERS_OFFLINE"]="1"
    from sentence_transformers import SentenceTransformer
    model=SentenceTransformer(str(path),device="cpu",local_files_only=True,trust_remote_code=False,model_kwargs={"use_safetensors":True})
    if model.get_sentence_embedding_dimension()!=DIM:raise ValueError("Unexpected embedding dimension")
    model.max_seq_length=512
    def embed(items):
        return model.encode(items,batch_size=8,show_progress_bar=False,normalize_embeddings=True).tolist()
    return embed

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--topic",choices=TOPICS,required=True);p.add_argument("--query",required=True)
    p.add_argument("--model-dir");p.add_argument("--threshold",type=float);p.add_argument("--corpus");p.add_argument("--output")
    a=p.parse_args()
    if bool(a.model_dir)!=(a.threshold is not None):p.error("Specify model directory and experimental threshold together")
    corpus=load_corpus(a.corpus) if a.corpus else load_corpus()
    ranking=HybridIndex(corpus,local_e5(a.model_dir) if a.model_dir else None).rank(a.query,a.topic,threshold=a.threshold)
    out={"schema":"chi.hybrid-candidates.v1","index_version":corpus["version"],"topic":a.topic,"experimental_threshold":a.threshold,"rankings":ranking,"review_status":"human-review-required","limitations":"Candidate rankings only; not factual answers, scientific confidence or validated relevance."}
    data=json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)
    if a.output:
        with Path(a.output).open("x",encoding="utf-8") as f:f.write(data+"\n")
    else:print(data)
if __name__=="__main__":main()
