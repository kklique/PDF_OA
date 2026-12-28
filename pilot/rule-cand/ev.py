import json,glob,re,collections,random
X="/tmp/claude-0/s/191095525325/scratchpad/rule/"; D={}
for f in glob.glob(X+"25*.jsonl"):
    for l in open(f): r=json.loads(l); D[r["id"]]=r
G=collections.defaultdict(list)
for m in("2502","2503"):
    recs=[json.loads(l) for l in open(f"/home/user/patent-aide/eval/notices/notice-{m}-v1.records.jsonl")]; first={}
    for r in recs: first[r["id"]]=min(r["send"],first.get(r["id"],"z"))
    for r in recs:
        if r["send"]==first[r["id"]]: G[r["id"]].append(r)
ids=[i for i in D if i in G]; print("문서",len(ids))
sq=lambda s:re.sub(r"\s","",s or ""); sp=lambda i:"dev" if int(i[-4:])%2 else "test"
has=lambda i,law:any(g["law"]==law for g in G[i])
def cov(i,law,c): return any(g["law"]==law and (g.get("claims") in(None,"all",[]) or c in g.get("claims")) for g in G[i])
def body(i,laws): return "".join(sq(g.get("body","")) for g in G[i] if g["law"] in laws)
pc=lambda a,b:f"{a}/{b}={a/b:.0%}" if b else "-"
BASE={l:sum(has(i,l) for i in ids)/len(ids) for l in("42-3-1","42-4-2","42-4-1")}; print("전체 지적률",{k:f"{v:.0%}" for k,v in BASE.items()})
def ment(i,num): # 통지가 이 부호를 문제 삼음
    b=body(i,("42-3-1","42-4-2","42-4-1")); return bool(re.search(r"부호",b)) and bool(re.search(rf"(?<!\d){re.escape(num)}(?![\d])",b))
print("== ① 설명의 부호 충돌")
sets={"아무 충돌":lambda r:r["ref"],"충돌 3개+":lambda r:r["ref"] if len(r["ref"])>=3 else [],"충돌 6개+":lambda r:r["ref"] if len(r["ref"])>=6 else [],"양쪽 3번+ 쓰임":lambda r:[x for x in r["ref"] if x[2]>=3 and x[4]>=3],"양쪽 5번+":lambda r:[x for x in r["ref"] if x[2]>=5 and x[4]>=5],"양쪽 3번+인 것이 2개+":lambda r:(lambda z:z if len(z)>=2 else [])([x for x in r["ref"] if x[2]>=3 and x[4]>=3])}
tgt=[i for i in ids if re.search(r"(동일|같은|하나의)[^.]{0,20}(도면)?부호|부호[^.]{0,50}(혼용|중복|상이|서로다른|다르게|일치하지)",body(i,("42-3-1","42-4-2","42-4-1")))]
print("부호를 문제 삼은 통지",len(tgt),collections.Counter(g["law"] for i in tgt for g in G[i] if "부호" in sq(g.get("body",""))))
for n,f in sets.items():
    for s in("dev","test"):
        H=[i for i in ids if sp(i)==s and f(D[i])]
        print(n,s,"문서",len(H),"42-3-1",pc(sum(has(i,"42-3-1") for i in H),len(H)),"그 부호를 실제 지적",pc(sum(any(ment(i,x[0]) for x in f(D[i])) for i in H),len(H)),"| 통지 재현",pc(sum(bool(f(D[i])) for i in tgt if sp(i)==s),sum(sp(i)==s for i in tgt)))
print("== ② 청구항 안 기호 충돌")
for s in("dev","test"):
    H=[(i,x) for i in ids if sp(i)==s for x in D[i]["sym"]]; 
    base=sum(sum(cov(i,"42-4-2",c) for c in range(1,D[i]["claims"]+1))/max(1,D[i]["claims"]) for i,_ in H)/max(1,len(H))
    strict=lambda i,x:any(sq(x["a"].split()[-1]) in sq(g.get("body","")) and sq(x["b"].split()[-1]) in sq(g.get("body","")) and re.search(rf"\(?{re.escape(x['s'])}\)?",g.get("body","")) for g in G[i] if g["law"] in("42-4-2","42-3-1") and (g.get("claims") in(None,"all",[]) or x["c"] in g.get("claims")))
    print(s,"문서",len({i for i,_ in H}),"지적",len(H),"42-4-2 일치",pc(sum(cov(i,"42-4-2",x["c"]) for i,x in H),len(H)),f"우연 {base:.0%}","두 이름을 실제로 지적",pc(sum(bool(strict(i,x)) for i,x in H),len(H)))
print("== ③ 겹친 조성 합")
R={}
for m in("2502","2503"):
    for l in open(f"/home/user/patent-aide/eval/data/notices/notice-{m}-v1.rules.v223i.jsonl"):
        r=json.loads(l); R[r["id"]]={c for n in r["n"] if n["type"]=="composition_sum" for c in n["claims"]}
SUM=lambda i,c:any(g["law"]=="42-4-2" and (g.get("claims") in(None,"all",[]) or c in g.get("claims")) and re.search(r"(합|총)[^.]{0,60}100|100[^.]{0,40}(초과|미만|넘|미달|만족)",sq(g.get("body",""))) for g in G[i])
tg=[i for i in ids if any(g["law"]=="42-4-2" and re.search(r"(합|총)[^.]{0,60}100(중량|질량|몰)?%?[^.]{0,30}(초과|미만|넘|미달|만족|되지)|100(중량|질량)?%[^.]{0,30}(초과|미만|넘|미달|만족)",sq(g.get("body",""))) for g in G[i])]
print("조성비 합을 문제 삼은 통지 문서",len(tg),"지금 규칙이 잡음",sum(bool(R.get(i)) for i in tg),"새 조건이 잡음",sum(bool(D[i]["comp"]) for i in tg),"둘 중 하나",sum(bool(R.get(i) or D[i]["comp"]) for i in tg))
for n,f in {"지금 규칙":lambda i:[(i,c) for c in R.get(i,())],"새 조건":lambda i:[(i,x["c"]) for x in D[i]["comp"]],"새로 더해지는 것":lambda i:[(i,x["c"]) for x in D[i]["comp"] if x["c"] not in R.get(i,())]}.items():
    for s in("dev","test"):
        H=[z for i in ids if sp(i)==s for z in f(i)]; base=sum(sum(cov(i,"42-4-2",c) for c in range(1,D[i]["claims"]+1))/max(1,D[i]["claims"]) for i,_ in H)/max(1,len(H))
        print(n,s,"문서",len({i for i,_ in H}),"지적",len(H),"42-4-2 일치",pc(sum(cov(i,"42-4-2",c) for i,c in H),len(H)),f"우연 {base:.0%}","합을 실제 지적",pc(sum(bool(SUM(i,c)) for i,c in H),len(H)))
