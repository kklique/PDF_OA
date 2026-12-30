// 성능 화면 '입력 형식·분야'·'한계'·평가요소 ⑥⑧의 수치(src/model/checks.json)를 현재 배포 보정으로 다시 잰다(평가 전용, 보정은 안 바꿈).
//   node --experimental-strip-types eval/control/checks-refresh.ts
// - field.pooled: 분야별 사람 '주의' 이상(1개 제외)·AI 탐지(학습에 쓴 1352건), 균형 단계
// - translated: 번역 출원 H-T 100건의 사람 오탐(표시 안 함·표시함), AI 탐지(표시 안 함·표시함, Gemini 따로)
// - h2l: 사람 글을 AI가 다듬은 글 40건의 '주의' 이상(학습에 쓴 글 포함)
// 학습에 쓴 사람 문서는 통합 문체 묶음을 교차 적합 값으로 잰다(eval/genset/unified-cf.ts).
// format(형식 바꿔 재기)과 field의 분야별 기준 시험(stratified·kwP)은 그때의 실험 결과라 그대로 둔다.
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { score, type Calibration, type Counts } from "/home/user/patent-aide/src/core/scoring/index.ts";
import { wilson } from "/home/user/patent-aide/src/core/stats.ts";
import { cfStyleValue } from "/home/user/patent-aide/eval/genset/unified-cf.ts";
import { withG } from "/home/user/patent-aide/eval/control/gstats.ts";
import { fieldOfRow } from "/home/user/patent-aide/eval/control/rowfield.ts";

const ROOT = "/home/user/patent-aide/";
const lines = (p: string) => readFileSync(resolve(ROOT, p), "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).filter((r) => !r.missing);
const cal = JSON.parse(readFileSync(resolve(ROOT, "src/model/calibration.json"), "utf8")) as Calibration;
const stats = (f: string, pred: (x: any) => boolean = () => true) => new Map(lines(`eval/reports/style/${f}`).filter(pred).map((x) => [x.id, withG(x.label, x.id, x.stats)]));
const asModules = (r: any, st?: Record<string, number>) =>
  r.modules.map((m: any) => ({
    ...m, checked: {}, durationMs: 0,
    findings: [
      ...m.findings.filter((f: any) => !(st && f.type === "style_stats")).map((f: any) => ({ ...f, title: "", fact: "", reason: "", source: "rule", locations: (f.locs ?? []).map((ref: string) => ({ kind: "paragraph", ref, excerpt: "" })) })),
      ...(m.module === "A2" && st ? [{ id: "A2-style_stats-eval", module: "A2", type: "style_stats", strength: "info", rawScore: 0.2, group: "info", title: "", fact: "", reason: "", source: "rule", locations: [], details: st }] : []),
    ],
  }));
const p = (r: any, st: Map<string, any>, o: { human: boolean; inTable: boolean; translated?: boolean }) =>
  score({ modules: asModules(r, st.get(r.id)), disclosedParagraphs: new Set(r.disclosed ?? []), field: fieldOfRow(r), counts: r.counts as Counts | undefined, translated: o.translated }, 3, cal, { loo: o.inTable, styleValue: o.inTable ? cfStyleValue(r.id, st.get(r.id)) : undefined }).p;
const rate = (xs: number[]) => +(xs.filter((x) => x >= 30).length / xs.length).toFixed(3);

const hStats = stats("stats.jsonl", (x) => x.label === "human" && x.rep === "pdf");
const humans = lines("eval/reports/control-h-v1/results.jsonl");
const aiStats = new Map([...stats("stats.jsonl", (x) => x.label === "ai"), ...stats("stats-genset-v2.jsonl"), ...stats("stats-genset-v3.jsonl"), ...stats("stats-genset-v6.jsonl")]);
const ais = ["genset", "genset-v2", "genset-v3", "genset-v6"].flatMap((d) => lines(`eval/reports/${d}/results.jsonl`));
const ht = lines("eval/reports/control-ht-v1/results.jsonl");
const htStats = stats("stats-ht.jsonl");


import { densityOf, groupRaw } from "/home/user/patent-aide/src/core/scoring/index.ts";
const M = "/tmp/claude-0/s/191095525325/scratchpad/ht100/";
const load = (n: string) => JSON.parse(readFileSync(M + `in-${n}.json`, "utf8")).map((r: any) => ({ ...r, input: { ...r.input, disclosedParagraphs: new Set(r.input.disclosedParagraphs) } }));
const sets = ["control-ht-v1", "control-ht-v2", "control-ht-v3"];
const H = sets.flatMap((s) => load(s).map((r: any) => ({ ...r, set: s }))).filter((r: any) => r.foreign !== false);
const noB2 = (inp: any) => ({ ...inp, modules: inp.modules.map((m: any) => ({ ...m, findings: m.findings.filter((f: any) => f.term !== "B2") })) });
const B = load("B").map((r: any) => noB2(r.input));
const K = ais.map((r: any) => noB2({ modules: asModules(r, aiStats.get(r.id)), disclosedParagraphs: new Set(r.disclosed ?? []), field: fieldOfRow(r), counts: r.counts }));
const hin = H.map((r: any) => noB2(r.input));
console.log("사람 번역문(외국 우선권 있는 것)", H.length, sets.map((s) => H.filter((r: any) => r.set === s).length));
const pc = (k: number, n: number) => `${k}/${n}=${((100 * k) / n).toFixed(1)}%`;
const li = 3, lvl = 4 as const;
// ① 지금(v2.33): translated 그대로
for (const lv of [4, 3] as const) for (const s of [...sets, "전체"]) {
  const x = H.filter((r: any) => s === "전체" || r.set === s);
  const ps = x.map((r: any) => score({ ...r.input, translated: true }, lv, cal).p);
  const n = ps.filter((p: number) => p >= 30).length, [lo, hi] = wilson(n, x.length);
  console.log(`① 강도${lv} ${s}: ${pc(n, x.length)} [${(100 * lo).toFixed(1)}~${(100 * hi).toFixed(1)}] 높음 ${ps.filter((p: number) => p >= 60).length}`);
}
console.log("① 강도4 분야", ["elec_sw_ai", "mech", "chem", "bio"].map((f) => { const x = H.filter((r: any) => r.input.field === f); return f + " " + pc(x.filter((r: any) => score({ ...r.input, translated: true }, 4, cal).p >= 30).length, x.length); }).join(" · "));
// ② 번역문 분포로 바꾸기: 문체 묶음·이탈도 사람 표(V1), 거기에 Layer 1 표(V2). 5겹 교차검증
const g1i = cal.groups!.models.findIndex((m) => m.id === "G1");
function calFor(train: any[], layer: boolean): Calibration {
  const c: any = structuredClone(cal);
  const st: number[] = [], ge: number[] = [];
  for (const inp of train) { const s = score(inp, lvl, cal); if (s.style && !s.style.short && s.style.usedParts.join() === cal.fHuman!.style!.parts.map((p: any) => p.key).join()) st.push(s.style.value); if (s.genre && !s.genre.short) ge.push(s.genre.value); }
  const srt = (a: number[]) => a.sort((x, y) => x - y);
  c.fHuman.style.table = srt(st); c.fHuman.genre.table = srt(ge);
  if (!c.fHuman.style.parts) throw new Error("style");
  if (layer) {
    const raws = train.map((inp) => { const s = score(inp, lvl, c); return groupRaw(c.groups.models[g1i], inp.modules, s.evidence, densityOf(inp, lvl, c)!, li); });
    c.groups.models[g1i].table[li] = srt(raws);
  }
  return c;
}
const fold = (i: number) => (i * 7919) % 5;
const res: Record<string, { h: number[]; b: number[][]; k: number[][] }> = { "지금 눈금": { h: hin.map((x) => score(x, lvl, cal).p), b: [B.map((x: any) => score(x, lvl, cal).p)], k: [K.map((x: any) => score(x, lvl, cal).p)] } };
for (const [name, layer] of [["V1 문체·이탈도 표", false], ["V2 + Layer 1 표", true]] as const) {
  const r = { h: new Array(hin.length), b: [] as number[][], k: [] as number[][] };
  for (let f = 0; f < 5; f++) {
    const c = calFor(hin.filter((_, i) => fold(i) !== f), layer);
    hin.forEach((x, i) => { if (fold(i) === f) r.h[i] = score(x, lvl, c).p; });
    r.b.push(B.map((x: any) => score(x, lvl, c).p)); r.k.push(K.map((x: any) => score(x, lvl, c).p));
  }
  res[name] = r;
}
const mean = (ps: number[][], t: number) => ps.reduce((s, p) => s + p.filter((x) => x >= t).length, 0) / ps.length;
for (const [name, r] of Object.entries(res)) {
  console.log("==", name);
  for (const t of [30, 35, 40, 45, 50]) console.log(`  경계 ${t}: 사람 ${pc(r.h.filter((x) => x >= t).length, r.h.length)} · AI 작성·번역 ${mean(r.b, t).toFixed(1)}/50 · 한국어 AI ${mean(r.k, t).toFixed(0)}/1352`);
  let best = -1; for (let t = 20; t <= 59; t++) if (mean(r.b, t) >= 46 && mean(r.k, t) >= 1296) best = t;
  console.log(`  탐지 조건을 지키는 가장 높은 경계 ${best}: 사람 ${best < 0 ? "-" : pc(r.h.filter((x) => x >= best).length, r.h.length)}`);
}

const q = (a: number[]) => { const s = [...a].sort((x, y) => x - y); return [0.5, 0.9].map((p) => s[Math.floor(p * (s.length - 1))].toFixed(2)); };
const hs = hin.map((x) => score(x, lvl, cal));
console.log("문체 값 중앙·90% — 번역문", q(hs.filter((s) => s.style && !s.style.short).map((s) => s.style!.value)), "국내 사람 표", q(cal.fHuman!.style!.table));
console.log("이탈도 값 중앙·90% — 번역문", q(hs.filter((s) => s.genre && !s.genre.short).map((s) => s.genre!.value)), "국내 사람 표", q(cal.fHuman!.genre!.table));

console.log("== 같은 탐지 수준 비교(경계 20~95)");
for (const [name, r] of Object.entries(res)) for (const [bm, km] of [[46, 1296], [48, 1316]] as const) {
  let best = -1; for (let t = 20; t <= 95; t++) if (mean(r.b, t) >= bm && mean(r.k, t) >= km) best = t;
  const n = best < 0 ? -1 : r.h.filter((x) => x >= best).length;
  console.log(`  ${name} · 탐지 AI번역 ≥${bm}/50·한국어 ≥${km} : 경계 ${best} · 사람 ${pc(n, r.h.length)} · AI 작성·번역 ${mean(r.b, best).toFixed(1)} · 한국어 ${mean(r.k, best).toFixed(0)}`);
}
