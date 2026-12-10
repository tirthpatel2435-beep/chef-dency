#!/usr/bin/env python3
"""Build a deduplicated, bounded-memory offline entity Q&A pack from CC0 Wikidata metadata.
Each record answers an exact 'what/who is <title>?' question, not an invented explanation.
No model, credentials, private data, or paid service.
"""
import collections, gzip, json, os, pathlib, re, sys, unicodedata, urllib.request
SOURCE = "https://huggingface.co/datasets/dhruv-anand-aintech/en_wikidata_5M_entities/resolve/main/en_wikidata_5M_entities.jsonl.gz"
ALT = "https://huggingface.co/datasets/Vijaysr4/en_wikidata_5M_entities/resolve/main/en_wikidata_5M_entities.jsonl.gz"
def normalize(s):
    return re.sub(r"[_\s]+"," ",unicodedata.normalize("NFKC",s).lower()).strip().rstrip("?!.").strip()
def bucket(s):
    h=2166136261
    for c in s: h=((h^ord(c))*16777619)&0xffffffff
    return h%1024
def source_stream(path=None):
    if path: return gzip.open(path,"rt",encoding="utf-8")
    for url in (SOURCE,ALT):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Chef-Dency-offline-knowledge/1.1"})
            response=urllib.request.urlopen(req,timeout=90)
            return __import__("io").TextIOWrapper(gzip.GzipFile(fileobj=response),encoding="utf-8")
        except Exception as e: print("Source unavailable:",url,type(e).__name__,str(e)[:160],file=sys.stderr)
    raise RuntimeError("No verified source reachable")
def build(out,target=1_000_000,local=None):
    out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
    # Store intermediate JSON lines in 1024 small files; keep no more than 64 descriptors open.
    tmp=out.parent/".tirth-build";tmp.mkdir(exist_ok=True)
    handles=collections.OrderedDict(); counts=[0]*1024;seen=set(); seen_ids=set()
    try:
        with source_stream(local) as stream:
            for line in stream:
                try: row=json.loads(line)
                except ValueError: continue
                qid=row.get("qid");title=row.get("enwiki_title") or row.get("label");desc=row.get("description")
                if not isinstance(qid,str) or not re.fullmatch(r"Q[1-9]\d*",qid): continue
                if not isinstance(title,str) or not isinstance(desc,str): continue
                title=title.replace("_"," ").strip();desc=desc.strip(); key=normalize(title)
                if not 2<=len(key)<=180 or not 8<=len(desc)<=500 or key in seen or qid in seen_ids: continue
                if re.search(r"(?:Wikimedia disambiguation page|Wikimedia category|Wikimedia template|Wikimedia list article)",desc,re.I):continue
                if any(ord(c)<32 for c in title+desc):continue
                # Exclude descriptions of private contact details and potentially identifying personal records.
                if re.search(r"\b(?:telephone number|home address|email address|social security number)\b",desc,re.I):continue
                b=bucket(key)
                if b not in handles:
                    if len(handles)>=64: handles.popitem(last=False)[1].close()
                    handles[b]=open(tmp/f"{b:04}.jsonl","a",encoding="utf-8")
                handles.move_to_end(b); handles[b].write(json.dumps([key,title,desc,qid],ensure_ascii=False,separators=(",",":"))+"\n")
                seen.add(key);seen_ids.add(qid);counts[b]+=1
                if len(seen)%100000==0:print("Unique accepted Q&A:",len(seen),flush=True)
                if len(seen)>=target:break
    finally:
        for f in handles.values():f.close()
    if len(seen)!=target:raise RuntimeError(f"Expected {target} unique questions; found {len(seen)}")
    total=0
    for b in range(1024):
        p=tmp/f"{b:04}.jsonl"
        data=[json.loads(l) for l in p.open(encoding="utf-8")] if p.exists() else []
        assert len(data)==counts[b] and all(bucket(x[0])==b for x in data)
        (out/f"{b:04}.json").write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
        total+=len(data)
        if p.exists():p.unlink()
    tmp.rmdir()
    manifest={"version":1,"records":total,"shards":1024,"kind":"unique English entity-description Q&A","source":SOURCE,"license":"CC0-1.0 (Wikidata structured metadata)","limitations":"Short source descriptions, not independently fact checked or translated. Snapshot, not live news. One exact unique normalized title per record."}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest),flush=True)
if __name__=="__main__":
    build(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1000000,sys.argv[3] if len(sys.argv)>3 else None)
