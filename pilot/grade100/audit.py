import json,glob,collections
B="/root/.claude/projects/-home-user/3ef2e3e6-2201-5c41-836d-284d6922e942/subagents/workflows/"
M="/tmp/claude-0/s/191095525325/scratchpad/grade100/"
bad={};mod=collections.Counter();n=0;grep=[]
for f in glob.glob(B+"wf_7b723b27-a2f/agent-*.jsonl")+glob.glob(B+"wf_dbe59d64-965/agent-*.jsonl"):
    t="";req=None;m=set();done=False;cmds=[]
    for l in open(f):
        d=json.loads(l).get("message") or {}; c=d.get("content")
        if d.get("model") and d["model"]!="<synthetic>": m.add(d["model"][-3:])
        for b in c if isinstance(c,list) else []:
            if b.get("type")=="tool_use":
                s=json.dumps(b["input"],ensure_ascii=False)
                for v in "bv":
                    k=s.find(f"/grade100/{v}/N")
                    if k>=0: req=(v,s[k+12:k+22])
                if b["name"] in("Bash","Grep"): cmds.append(s)
                if b["name"]=="SubagentHandback": done=True
            if b.get("type")=="tool_result": x=b["content"]; t+=(x if isinstance(x,str) else "".join(y.get("text","") for y in x))+"\n"
    if not req: continue
    v,i=req
    n+=1; mod[(v,"+".join(sorted(m)))]+=1
    miss=sum(1 for s in open(f"{M}{v}/{i}.{'V' if v=='v' else 'R'}.req.md").read().split("\n") if s.strip() and s.strip()[:200] not in t)
    if miss: bad[req]=min(miss,bad.get(req,9**9))
    else: bad[req]=0
    if any(("grep" in c or '"pattern"' in c) for c in cmds): grep.append(req)
print("실행",n,"못 읽은 줄",{k:v for k,v in bad.items() if v}); print(mod); print("검색 사용",grep)
