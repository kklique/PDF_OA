# 유지만 남겼을 때 거절이유 재현율 — ai-eval의 content()를 그대로 쓴다
import json,runpy,sys,io,contextlib
S="/tmp/claude-0/s/191095525325/scratchpad/";m=sys.argv[1]
sys.argv=["x","--set",f"notice-{m}-v1","--dir",S+f"r100n/ev/b{m}"]
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(S+"r100n/ai-eval.py")
E=json.load(open(S+"grade100/ev/verify.json"));content,strict=g["content"],g["strict"]; G={"42-3-1","42-4-1","42-4-2"}
c=dict(n=0,ai=0,keep=0,notwrong=0,top=0)
for f in g["files"]:
    d=json.load(open(f));i=d["id"]
    if i not in E: continue
    cq={}
    for r in d["raw"]:
        for it in ((r.get("data") or {}).get("items") or []): cq[(it["kind"],tuple(it.get("claims") or []))]=(it.get("claim_quote") or "")+" "+((it.get("evidence") or {}).get("quote") or "")[:200]
    Q=[{**n,"cq":cq.get((n["type"],tuple(n["claims"])),"")} for n in E[i]]
    for x in g["grounds"].get(i,[]):
        if x["law"] not in G: continue
        c["n"]+=1; h=[n for n in Q if content(n,x)]
        c["ai"]+=bool(h);c["keep"]+=any(n["holds"]=="keep" for n in h);c["notwrong"]+=any(n["holds"]!="wrong" for n in h)
print(m,c)
