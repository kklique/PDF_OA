import json,glob,collections
bad={};mod=collections.Counter();n=0
for f in glob.glob("/root/.claude/projects/-home-user/3ef2e3e6-2201-5c41-836d-284d6922e942/subagents/workflows/wf_*/agent-*.jsonl"):
    t="";req=None;m=set();done=False
    for l in open(f):
        d=json.loads(l).get("message") or {}; c=d.get("content")
        if d.get("model") and d["model"]!="<synthetic>": m.add(d["model"][-3:])
        for b in c if isinstance(c,list) else []:
            if b.get("type")=="tool_use":
                s=json.dumps(b["input"]); 
                for v in "bh":
                    k=s.find(f"/r100n/{v}/N")
                    if k>=0: req=(v,s[k+9:k+19])
                if b["name"]=="SubagentHandback": done=True
            if b.get("type")=="tool_result": x=b["content"]; t+=(x if isinstance(x,str) else "".join(y.get("text","") for y in x))+"\n"
    if not req or not done: continue
    n+=1; mod[(req[0],"+".join(sorted(m)))]+=1
    miss=sum(1 for s in open(f"/tmp/claude-0/s/191095525325/scratchpad/r100n/{req[0]}/{req[1]}.R.req.md").read().split("\n") if s.strip() and s.strip()[:200] not in t)
    if miss: bad[req]=miss
print("끝난 실행",n,"못 읽은 줄",bad); print(mod)
