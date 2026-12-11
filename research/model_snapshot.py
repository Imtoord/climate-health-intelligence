"""Audit a clean, operator-reviewed local E5 snapshot; no model loading or network."""
import hashlib
import json
from pathlib import Path

MODEL_ID="intfloat/multilingual-e5-small"
REVISION="8d923955b027282ba975c0a4c825486c9ca4c490"
WEIGHT_SHA256="1a55775f53449dac10a2bcbc312469fac40b96d53198c407081a831f81c98477"
FILES=frozenset(("model.safetensors","config.json","modules.json","sentence_bert_config.json",
 "sentencepiece.bpe.model","special_tokens_map.json","tokenizer.json","tokenizer_config.json","1_Pooling/config.json"))
MODULES=[
 {"idx":0,"name":"0","path":"","type":"sentence_transformers.models.Transformer"},
 {"idx":1,"name":"1","path":"1_Pooling","type":"sentence_transformers.models.Pooling"},
 {"idx":2,"name":"2","path":"2_Normalize","type":"sentence_transformers.models.Normalize"},
]
def hash_file(path,limit):
    size=0
    h=hashlib.sha256()
    with path.open("rb") as stream:
        while chunk:=stream.read(1024*1024):
            size+=len(chunk)
            if size>limit:raise ValueError("Model artifact exceeds size limit")
            h.update(chunk)
    if not size:raise ValueError("Empty model artifact")
    return {"bytes":size,"sha256":h.hexdigest()}
def fingerprint(root):
    path=Path(root)
    if path.is_symlink() or not path.is_dir():raise ValueError("Clean local model directory required")
    found={}
    for item in path.rglob("*"):
        relative=item.relative_to(path).as_posix()
        if item.is_symlink():raise ValueError("Symlink not permitted in model snapshot")
        if item.is_dir():
            if relative not in ("1_Pooling","2_Normalize"):raise ValueError("Unexpected model directory")
            continue
        if not item.is_file() or relative not in FILES:raise ValueError("Unexpected model file")
        found[relative]=hash_file(item,512*1024*1024 if relative=="model.safetensors" else 32*1024*1024)
    if set(found)!=FILES:raise ValueError("Required model files missing")
    if found["model.safetensors"]["sha256"]!=WEIGHT_SHA256:raise ValueError("Published weight digest mismatch")
    if json.loads((path/"modules.json").read_bytes())!=MODULES:raise ValueError("Unexpected model module configuration")
    # Only the weights have an externally pinned digest; other hashes identify the local files.
    return {"model_id":MODEL_ID,"weight_reference_revision":REVISION,"weight_digest_verified":True,
            "files":found,"snapshot_sha256":hashlib.sha256(json.dumps(found,sort_keys=True,separators=(",",":")).encode()).hexdigest()}
