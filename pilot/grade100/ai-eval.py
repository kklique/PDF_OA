"""AI 심층분석 결과(eval/notice/pilot.ts 출력)를 첫 의견제출통지서와 대조한다(2026-12-08 AI 10건 시험). 원문은 출력하지 않고 집계·용어만.
python3 -I eval/notice/ai-eval.py --set notice-2501-v1 --dir eval/data/notices/pilot/ai10-gpt55 [--show]
- 거절이유마다: 규칙 지적이 잡았나(조문·청구항 / 용어까지), AI 지적이 잡았나, 둘을 합치면
- AI 지적마다: 같은 조문·겹치는 청구항의 거절이유가 있나(일치), 인용한 청구항 문구·사실의 핵심 낱말이 셋 이상 그 통지 본문에 나오나(내용 일치 — 실시가능·뒷받침·명확성은 서로 바꿔 쳐줌)
"""
import argparse, collections, glob, json, os, re, sys, runpy, io, contextlib
ap = argparse.ArgumentParser(); ap.add_argument("--set", default="notice-2501-v1"); ap.add_argument("--dir", required=True, nargs="+"); ap.add_argument("--show", action="store_true"); ap.add_argument("--hide", nargs="*", default=[], help="이 AI 유형(kind)은 기본 표시에서 빼고 셈")
a = ap.parse_args()
root = "/home/user/patent-aide"
sys.argv = ["ab.py", "--set", a.set, "--base", f"{root}/eval/data/notices/{a.set}.rules.v223i.jsonl", "--new", f"{root}/eval/data/notices/{a.set}.rules.v223i.jsonl"]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(root, "eval/notice/ab.py"))
grounds, same, strict, gkey = g["grounds"], g["same"], g["strict"], g["gkey"]
STOP = set("상기 포함 포함하는 포함하고 있는 있으며 하는 되는 위한 이용 이용한 통해 것을 것으로 대한 각각 적어도 하나 하나의 또는 그리고 따라 따른 경우 단계 방법 장치 시스템 구성 청구항 발명 설명 기재 기재되어 실시예".split())
def words(t):
    ws = re.findall(r"[가-힣A-Za-z0-9\-]{2,}", t or "")
    ws = [re.sub(r"(을|를|이|가|은|는|의|에|에서|으로|로|와|과|및|하는|되는|된|한|인)$", "", w) for w in ws]
    return {w for w in ws if len(w) >= 3 and w not in STOP and not w.isdigit()}
GROUP = {"42-3-1", "42-4-1", "42-4-2"}
def content(n, g):
    """내용 일치: 같은 조문 묶음(실시가능·뒷받침·명확성은 한 결함을 함께 통지하므로 서로 바꿔 쳐줌)·겹치는 청구항이고,
    AI가 인용한 청구항 문구·사실의 핵심 낱말이 셋 이상 통지 본문에 나온다"""
    if not (n["law"] == g["law"] or (n["law"] in GROUP and g["law"] in GROUP)): return False
    gc = g.get("claims"); gc = None if gc in (None, "all", []) else set(gc)
    if gc is not None and n["claims"] and not gc & set(n["claims"]): return False
    body = re.sub(r"\s", "", g.get("body", ""))
    return sum(w in body for w in words((n.get("cq") or "") + " " + n["fact"])) >= 3
rec = collections.defaultdict(collections.Counter); prec = collections.defaultdict(collections.Counter); cost = 0.0; rows = []
files = sorted(f for dd in a.dir for f in glob.glob(f"{dd}/*.json")); neg = collections.Counter()
for f in files:
    d = json.load(open(f)); i = d["id"]; cost += d.get("cost", 0)
    cqs = {}
    for r in d.get("raw", []):
        for it in ((r.get("data") or {}).get("items") or []):
            cqs[(it.get("kind"), tuple(it.get("claims") or []))] = (it.get("claim_quote") or "") + " " + ((it.get("evidence") or {}).get("quote") or "")[:200]
    flat = lambda pred: [{"type": x["type"], "law": n["law"], "sub": n.get("sub"), "claims": n["claims"], "text": n["text"], "fact": x["fact"], "cq": cqs.get((x["type"], tuple(n["claims"])), "")} for x in d["findings"] if pred(x) for n in x["notices"]]
    ai, rule = flat(lambda x: x["source"] != "rule" and x["type"] not in a.hide), flat(lambda x: x["source"] == "rule")
    gs = grounds.get(i, [])
    for x in gs:
        k = gkey(x) + (" · " + "/".join(x.get("labels") or []) if x["law"] in ("42-3-1", "42-4-1") else "")
        r = rec[gkey(x)]
        rh, rs = any(same(n, x) for n in rule), any(strict(n, x) for n in rule)
        ah, as_ = any(same(n, x) for n in ai), any(content(n, x) for n in ai)
        r["n"] += 1; r["rule"] += rh; r["rule_s"] += rs; r["ai"] += ah; r["ai_s"] += as_; r["both"] += rh or ah; r["both_s"] += rs or as_
        rows.append((i, k, x.get("claims"), "규칙" if rs else "", "AI" if ah else "", "AI내용" if as_ else ""))
    if not any(x["law"] in GROUP for x in gs): neg["docs"] += 1; neg["ai"] += len(ai); neg["flagged"] += bool(ai)
    for n in ai:
        p = prec[(n["type"], n["law"])]; p["n"] += 1; p["hit"] += any(same(n, x) for x in gs); p["strict"] += any(content(n, x) for x in gs)
        if a.show: print("  AI", i, n["type"], n["law"], n["claims"][:6], "일치" if any(same(n, x) for x in gs) else "-", "내용" if any(content(n, x) for x in gs) else "-", n["fact"][:60])
pct = lambda h, n: f"{h / n:.0%}" if n else "-"

print(f"# AI 시험 {' + '.join(d.rstrip('/').split('/')[-1] for d in a.dir)} — 문서 {len(files)}건 · 비용 ${cost:.3f}" + (f" · 뺀 유형 {', '.join(a.hide)}" if a.hide else "") + "\n")
tot = collections.Counter()
for p in prec.values(): tot.update(p)
print(f"AI 지적 {tot['n']}개 · 조문·청구항 일치 {pct(tot['hit'], tot['n'])} · 내용 일치 {pct(tot['strict'], tot['n'])}")
print(f"실시가능·뒷받침·명확성 거절이유가 없는 문서 {neg['docs']}건: AI가 지적한 문서 {neg['flagged']}건 · 지적 {neg['ai']}개\n")
print("| 조문 | 거절이유 | 규칙(일치/용어) | AI(일치/내용) | 규칙+AI(일치/용어·내용) |\n|---|---|---|---|---|")
for k, r in sorted(rec.items()):
    print(f"| {k} | {r['n']} | {pct(r['rule'], r['n'])} / {pct(r['rule_s'], r['n'])} | {pct(r['ai'], r['n'])} / {pct(r['ai_s'], r['n'])} | {pct(r['both'], r['n'])} / {pct(r['both_s'], r['n'])} |")
print("\n| AI 유형 | 조문 | 지적 | 조문·청구항 일치 | 내용 일치 |\n|---|---|---|---|---|")
for (t, l), p in sorted(prec.items(), key=lambda x: -x[1]["n"]):
    print(f"| {t} | {l} | {p['n']} | {pct(p['hit'], p['n'])} | {pct(p['strict'], p['n'])} |")
if a.show:
    for r in rows: print(*r)
