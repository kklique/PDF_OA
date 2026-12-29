import json,random,collections,runpy,io,contextlib,sys
S="/tmp/claude-0/s/191095525325/scratchpad/";M=S+"grade100/"
with contextlib.redirect_stdout(io.StringIO()): A=runpy.run_path(M+"audit.py")
gset=set(A["grep"]); import os
allr={(v,f[:10]) for v in "bv" for f in os.listdir(M+v)}; print("기록에서 못 찾은 실행",sorted(allr-set(A["bad"])))
G=("42-3-1","42-4-1","42-4-2"); STR={"enable_no_data","enable_manufacture","support_broad"}
gr=lambda n:"A" if n["conf"]=="high" and n["type"] in STR else "B" if n["conf"]=="high" or n["type"] in STR else "C"
pct=lambda a,b:f"{a}/{b}={a/b:.0%}" if b else "-"
rate=lambda q,h="hitc":sum(x[h] for x in q)/len(q) if q else float("nan")
show=lambda l,q:print(f"  {l:22s} 내용 {pct(sum(x['hitc'] for x in q),len(q))}  조문 {pct(sum(x['hit'] for x in q),len(q))}")
def boot(D,f,B=2000):
    random.seed(1);ids=sorted(D);r=[]
    for _ in range(B):
        q=[n for i in (random.choice(ids) for _ in ids) for n in D[i]]; v=f(q)
        if v==v: r.append(v)
    r.sort(); return f"{f([n for i in ids for n in D[i]]):+.1%} [{r[int(.025*len(r))]:+.1%},{r[int(.975*len(r))]:+.1%}]"
dif=lambda p:lambda q:rate([x for x in q if p(x)])-rate([x for x in q if not p(x)])
new={**json.load(open(M+"ev/b2502.json")),**json.load(open(M+"ev/b2503.json"))}
print("== 1 새 문서",len(new)); D={i:d["ai"] for i,d in new.items()}; X=[n for q in D.values() for n in q]
show("전체",X)
for g in"ABC": show(g,[x for x in X if gr(x)==g])
show("A+B",[x for x in X if gr(x)!="C"])
print("  AB-C",boot(D,dif(lambda x:gr(x)!="C"))," A-BC",boot(D,dif(lambda x:gr(x)=="A")))
print("  AB-C 검색 쓴 실행 빼고",boot({i:q for i,q in D.items() if("b",i) not in gset},dif(lambda x:gr(x)!="C")))
print("  조문 AB-C",boot(D,lambda q:rate([x for x in q if gr(x)!="C"],"hit")-rate([x for x in q if gr(x)=="C"],"hit")))
show("high",[x for x in X if x["conf"]=="high"]);show("medium",[x for x in X if x["conf"]!="high"])
print("  high-med",boot(D,dif(lambda x:x["conf"]=="high"))," 유형",boot(D,dif(lambda x:x["type"] in STR)))
for t,c in collections.Counter(x["type"] for x in X).most_common(12): show(t,[x for x in X if x["type"]==t])
gs=[g for d in new.values() for g in d["g"] if g["law"] in G]; print("  거절이유",len(gs),"규칙",sum(g["rules"] for g in gs),"규칙+AI",sum(bool(g["rules"] or g["aic"]) for g in gs),"문서당 AI",len(X)/len(new))
pos=[i for i in new if any(g["law"] in G for g in new[i]["g"])];print("  기재불비 있는 문서",len(pos)); 
for g in"ABC": show(g+" (있는 문서만)",[x for i in pos for x in D[i] if gr(x)==g])
print("== 2 재검증"); old={**json.load(open(S+"r100n/ev/b2502.json")),**json.load(open(S+"r100n/ev/b2503.json"))}; E={};miss=0
for i,d in old.items():
    if not d["ai"]: continue
    v={x["n"]:x for x in json.load(open(f"{M}rv/{i}.V.json"))["items"]}; E[i]=[]
    for k,n in enumerate(d["ai"]):
        if k not in v: miss+=1; continue
        E[i].append({**n,"holds":v[k]["holds"],"likely":v[k]["likely"],"k":k})
Y=[n for q in E.values() for n in q]; print("지적",len(Y),"빠진 답",miss)
for h in("keep","weak","wrong"): show(h,[x for x in Y if x["holds"]==h])
kp=lambda x:x["holds"]=="keep"; print("  keep-나머지",boot(E,dif(kp)))
print("  검색 쓴 실행 빼고",boot({i:q for i,q in E.items() if("v",i) not in gset},dif(kp)))
for g in"ABC":
    for l,p in(("keep",kp),("나머지",lambda x:not kp(x))): show(g+" "+l,[x for x in Y if gr(x)==g and p(x)])
print("  B·C 안 keep차",*[g+" "+boot({i:[x for x in q if gr(x)==g] for i,q in E.items()},dif(kp)) for g in"BC"])
def auc(q,f):
    a=[f(x) for x in q if x["hitc"]];b=[f(x) for x in q if not x["hitc"]]; return sum((u>w)+.5*(u==w) for u in a for w in b)/len(a)/len(b) if a and b else float("nan")
gi=lambda x:"CBA".index(gr(x)); hi=lambda x:x["conf"]=="high"; li=lambda x:x["likely"]
for l,f in(("likely",li),("등급",gi),("확신도",hi),("등급+likely",lambda x:gi(x)*20+li(x))): print("  AUC",l,round(auc(Y,f),3))
print("  AUC차 likely-등급",boot(E,lambda q:auc(q,li)-auc(q,gi),300)," (등급+likely)-등급",boot(E,lambda q:auc(q,lambda x:gi(x)*20+li(x))-auc(q,gi),300))
for a,b in((0,20),(20,35),(35,50),(50,65),(65,101)): show(f"likely {a}~{b-1}",[x for x in Y if a<=li(x)<b])
json.dump(E,open(M+"ev/verify.json","w"),ensure_ascii=False)
