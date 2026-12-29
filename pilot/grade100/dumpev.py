
import runpy,sys,io,contextlib,json
v,m=sys.argv[1:]
N="/tmp/claude-0/s/191095525325/scratchpad/grade100/"
sys.argv=["x","--set",f"notice-{m}-v1","--dir",N+f"ev/{v}{m}"]
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(N+"ai-eval.py")
out={}; same,content,strict=g["same"],g["content"],g["strict"]
for f in g["files"]:
    d=json.load(open(f)); i=d["id"]; gs=g["grounds"].get(i,[]); conf={}; cq={}
    for r in d.get("raw",[]):
        for it in ((r.get("data") or {}).get("items") or []):
            k=(it.get("kind"),tuple(it.get("claims") or [])); conf[k]=it.get("confidence"); cq[k]=(it.get("claim_quote") or "")+" "+((it.get("evidence") or {}).get("quote") or "")[:200]
    ai=[];ru=[]
    for x in d["findings"]:
        for n in x["notices"]:
            k=(x["type"],tuple(n["claims"])); y={"type":x["type"],"law":n["law"],"sub":n.get("sub"),"claims":n["claims"],"text":n["text"],"fact":x["fact"],"cq":cq.get(k,""),"conf":conf.get(k)}
            (ru if x["source"]=="rule" else ai).append(y)
    out[i]={"g":[{"law":x["law"],"claims":x.get("claims"),"labels":x.get("labels"),"body":x.get("body",""),"ai":any(same(n,x) for n in ai),"aic":any(content(n,x) for n in ai),"rule":any(same(n,x) for n in ru),"rules":any(strict(n,x) for n in ru)} for x in gs],
      "ru":[{"law":n["law"],"claims":n["claims"],"text":n["text"],"type":n["type"]} for n in ru],
      "ai":[{**{k:n[k] for k in("type","law","claims","conf","fact","text")},"hit":any(same(n,x) for x in gs),"hitc":any(content(n,x) for x in gs)} for n in ai]}
json.dump(out,open(N+f"ev/{v}{m}.json","w"),ensure_ascii=False)
