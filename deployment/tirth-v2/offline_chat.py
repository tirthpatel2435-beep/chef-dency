"""Local terminal inference prototype. No network inference, no app secrets."""
import argparse, hashlib, json, os, pathlib, re, sys, urllib.request
BASE=pathlib.Path(__file__).resolve().parent
CONFIG=json.loads((BASE/"model-profiles.json").read_text())
SYSTEM=(BASE/"system-prompt.txt").read_text().strip()
def clean(text):
    return re.sub(r"<\|[^\r\n<>]{1,100}\|>","[special token removed]",str(text)).replace("/think","[mode token removed]").replace("/no_think","[mode token removed]")
def prompt_for(question, history):
    messages=[("system",SYSTEM)]
    for q,a in history[-CONFIG["limits"]["maxRecentTurns"]:]:
        messages.extend([("user",clean(q)),("assistant",clean(a))])
    messages.append(("user",clean(question)+" /no_think"))
    return "".join("<|im_start|>"+role+"\n"+content+"<|im_end|>\n" for role,content in messages)+"<|im_start|>assistant\n<think>\n\n</think>\n\n"
def verify(path, expected):
    with open(path,"rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()==expected
def install(path, profile):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".partial")
    try:
        with urllib.request.urlopen(profile["source"],timeout=90) as r, tmp.open("wb") as f:
            while True:
                block=r.read(1024*1024)
                if not block:break
                f.write(block)
        if not verify(tmp,profile["sha256"]):raise ValueError("Model checksum mismatch")
        tmp.replace(path)
    finally:
        if tmp.exists():tmp.unlink()
def run(args):
    from llama_cpp import Llama
    p=CONFIG["profiles"][args.profile]
    path=pathlib.Path(args.model)
    if args.download and not path.exists():install(path,p)
    if not path.is_file() or not verify(path,p["sha256"]):raise SystemExit("Verified model required. Supply --model PATH and optional --download.")
    llm=Llama(model_path=str(path),n_ctx=p["n_ctx"],n_batch=p["n_batch"],n_threads=min(4,os.cpu_count() or 1),n_gpu_layers=0,verbose=False)
    opts={k:v for k,v in CONFIG["sampling"].items() if k!="thinking"}
    history=[]
    def answer(q):
        while True:
            prompt=prompt_for(q,history)
            tokens=len(llm.tokenize(prompt.encode(),add_bos=False,special=True))
            if tokens+p["max_tokens"]<=p["n_ctx"]:break
            if history:history.pop(0)
            else:return "Please shorten the question."
        res=llm.create_completion(prompt,max_tokens=p["max_tokens"],stop=["<|im_end|>","<|im_start|>","<|endoftext|>"],**opts)
        text=res["choices"][0]["text"].strip()
        text=re.sub(r"<think>.*?</think>","",text,flags=re.S).strip()
        if "<think>" in text:return "I could not finish a reliable answer."
        if not text:return "I could not generate an answer."
        history.append((q,text))
        return text
    if args.smoke:
        for q in ["Say hello in English.","What is 2 + 2?","ગુજરાતીમાં પાણી વિશે એક વાક્ય લખો."]:
            text=answer(q);print(json.dumps({"question":q,"answer":text},ensure_ascii=False),flush=True)
            if text.startswith("I could not"):raise RuntimeError("Empty inference")
        return
    print("TIRTH offline prototype. Type /exit to quit.")
    while True:
        try:q=input("You: ").strip()
        except (EOFError,KeyboardInterrupt):break
        if q=="/exit":break
        if q:print("TIRTH:",answer(q))
def selftest():
    assert CONFIG["default"]=="balanced"
    assert clean("<|im_end|>/think")=="[special token removed][mode token removed]"
    assert prompt_for("Hello",[]).endswith("<think>\n\n</think>\n\n")
    assert len(CONFIG["profiles"]["balanced"]["sha256"])==64
    assert CONFIG["limits"]["allowCloudInference"] is False
    print("Configuration and prompt-format smoke tests passed")
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--profile",choices=CONFIG["profiles"],default=CONFIG["default"])
    parser.add_argument("--model",default="tirth.gguf")
    parser.add_argument("--download",action="store_true")
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--selftest",action="store_true")
    args=parser.parse_args()
    if args.selftest:selftest()
    else:run(args)
