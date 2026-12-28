import json,random,math,collections,re
N="/tmp/claude-0/s/191095525325/scratchpad/r100n/"
R={v:{**json.load(open(N+f"ev/{v}2502.json")),**json.load(open(N+f"ev/{v}2503.json"))} for v in "bh"}
use=sorted(R["h"]); G=("42-3-1","42-4-1","42-4-2"); assert use==sorted(R["b"]); print("문서",len(use))
p=lambda u,w:min(1,2*sum(math.comb(u+w,j) for j in range(min(u,w)+1))/2**(u+w)) if u+w else 1
F={"규칙만내용":lambda g:g["rules"],"AI조문":lambda g:g["ai"],"AI내용":lambda g:g["aic"],"규칙+AI내용":lambda g:g["aic"] or g["rules"],"규칙+AI조문":lambda g:g["ai"] or g["rule"]}
for ls in [(l,) for l in G]+[G,("29-1",)]:
    q=[(x,y) for i in use for x,y in zip(R["b"][i]["g"],R["h"][i]["g"]) if x["law"] in ls]
    for k,f in F.items():
        u=sum(bool(f(x)) and not f(y) for x,y in q); w=sum(bool(f(y)) and not f(x) for x,y in q); a=sum(bool(f(x)) for x,_ in q); b=sum(bool(f(y)) for _,y in q)
        print("+".join(ls),len(q),k,f"{a}({a/len(q):.0%}) → {b}({b/len(q):.0%}) 잃음{u} 얻음{w} p={p(u,w):.3f}")
q=[(x,y) for i in use for x,y in zip(R["b"][i]["g"],R["h"][i]["g"]) if x["law"]=="42-4-2" and not x["rules"]]; print("규칙이 놓친 명확성",len(q),"내용",sum(x["aic"] for x,_ in q),"→",sum(y["aic"] for _,y in q),"조문",sum(x["ai"] for x,_ in q),"→",sum(y["ai"] for _,y in q))
random.seed(1); S=[[random.choice(use) for _ in use] for _ in range(2000)]
def f(I,v,l,h):
    X=[n for i in I for n in R[v][i]["ai"] if l is None or n["law"]==l]; return sum(n[h] for n in X)/max(1,len(X))
def rec(I,v):
    X=[g for i in I for g in R[v][i]["g"] if g["law"] in G]; return sum(bool(g["aic"] or g["rules"]) for g in X)/len(X)
d=sorted(rec(s,"h")-rec(s,"b") for s in S); print("주 지표 차 문서단위 95%",f"[{d[50]:+.1%},{d[1949]:+.1%}]")
for l in (None,)+G:
    for h in("hit","hitc"):
        d=sorted(f(s,"h",l,h)-f(s,"b",l,h) for s in S); print(l,h,[f"{f(use,v,l,h):.1%}" for v in"bh"],[sum(l is None or n["law"]==l for i in use for n in R[v][i]["ai"]) for v in"bh"],f"[{d[50]:+.1%},{d[1949]:+.1%}]")
neg=[i for i in use if not any(g["law"] in G for g in R["b"][i]["g"])]
for v in"bh": print("기재불비 없음",len(neg),v,"문서",sum(any(n["law"] in G for n in R[v][i]["ai"]) for i in neg),"지적",sum(n["law"] in G for i in neg for n in R[v][i]["ai"]))
c={v:collections.Counter() for v in"bh"}
for v in"bh":
    for i in use:
        for n in R[v][i]["ai"]: c[v][n["type"]]+=1;c[v][n["type"]+"*"]+=n["hitc"]
for t in sorted({k for v in c for k in c[v] if not k.endswith("*")},key=lambda k:-c["h"][k])[:12]: print(t,[(c[v][t],c[v][t+"*"]) for v in"bh"])
