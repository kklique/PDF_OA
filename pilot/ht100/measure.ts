// 번역문 시험 채점: 세 집단을 같은 발췌·같은 분석으로 재고, 처리 방식 넷의 '주의' 이상 비율을 낸다
import { readFileSync, existsSync, writeFileSync } from "node:fs";
import { analyze, scoreInput } from "/home/user/patent-aide/src/core/analyze";
import { ingestText } from "/home/user/patent-aide/src/core/ingest/text";
import { recognize } from "/home/user/patent-aide/src/core/structure";
import { score, type Calibration } from "/home/user/patent-aide/src/core/scoring/index";
import { wilson } from "/home/user/patent-aide/src/core/stats";
import { load } from "/home/user/patent-aide/tests/regression/pilot";
const M = "/tmp/claude-0/s/191095525325/scratchpad/ht100/";
const cal = JSON.parse(readFileSync("/home/user/patent-aide/src/model/calibration.json", "utf8")) as Calibration;
const HEAD: [string, string][] = [["technical_field", "기술분야"], ["background", "발명의 배경이 되는 기술"], ["summary_of_invention", "발명의 내용"], ["problem", "해결하려는 과제"], ["solution", "과제의 해결 수단"], ["effect", "발명의 효과"], ["brief_description_of_drawings", "도면의 간단한 설명"]];
const chars = (s: string) => s.replace(/\s/g, "").length;
function parts(doc: any) {
  const by = (keys: string[]) => doc.paragraphs.filter((p: any) => keys.includes(p.section));
  return { head: by(HEAD.map((h) => h[0])), emb: by(["detailed_description"]) };
}
function build(doc: any, headN: number, embN: number) {
  const { head, emb } = parts(doc);
  const cut = (ps: any[], n: number) => { const out: any[] = []; let L = 0; for (const p of ps) { if (L >= n) break; out.push(p); L += chars(p.text); } return out; };
  let n = 0; const lines = ["【발명의 설명】", "【발명의 명칭】", doc.meta.title ?? "발명"];
  let last = "";
  for (const p of [...cut(head, headN), ...cut(emb, embN)]) {
    const h = p.section === "detailed_description" ? "발명을 실시하기 위한 구체적인 내용" : HEAD.find((x) => x[0] === p.section)![1];
    if (h !== last) { lines.push(`【${h}】`); last = h; }
    lines.push(`【${String(++n).padStart(4, "0")}】 ${p.text}`);
  }
  lines.push("【청구범위】");
  for (const c of doc.claims.slice(0, 15)) lines.push(`【청구항 ${c.no}】`, c.text);
  return lines.join("\n");
}
const lines = (p: string) => readFileSync(p, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const meta = JSON.parse(readFileSync(M + "src/docs2.json", "utf8"));
const ht = lines("/home/user/patent-aide/eval/datasets/control-ht-v1/manifest.jsonl");
const skip = new Set<string>(); // A·B 짝에서 빠진 것
type D = { id: string; g: "H" | "A" | "B"; doc: any; ipc: string };
const docs: D[] = [];
for (const x of meta) {
  const fa = `${M}t/${x.id}.ko.txt`, fb = `${M}rt/${x.id}.ko.txt`;
  if (!existsSync(fa) || !existsSync(fb)) { skip.add(x.id); continue; }
  for (const [g, f] of [["A", fa], ["B", fb]] as const) docs.push({ id: x.id, g, doc: recognize(ingestText(readFileSync(f, "utf8"), x.id + ".txt")).doc, ipc: x.ipc });
}
const med = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1];
const sum = (ps: any[]) => ps.reduce((s, p) => s + chars(p.text), 0);
const A = docs.filter((d) => d.g === "A");
const headN = med(A.map((d) => sum(parts(d.doc).head))), embN = med(A.map((d) => sum(parts(d.doc).emb)));
for (const x of ht) docs.push({ id: x.id, g: "H", doc: await load("/home/user/pdf_archive/control-ht-v1/human/" + x.id.concat(".pdf")), ipc: x.ipc });
console.log("빠진 짝", [...skip], "A 중앙 앞부분", headN, "실시", embN);
const out: any[] = [];
for (const d of docs) {
  const doc = recognize(ingestText(build(d.doc, headN, embN), d.id + ".txt")).doc;
  doc.meta.ipc = [d.ipc];
  const r = await analyze(doc);
  const inp = scoreInput(r);
  const row: any = { id: d.id, g: d.g, head: sum(parts(doc).head), emb: sum(parts(doc).emb), claims: doc.claims.length, v: {} };
  const drop = (pred: (f: any) => boolean) => ({ ...inp, modules: inp.modules.map((m: any) => ({ ...m, findings: m.findings.filter((f: any) => !pred(f)) })) });
  const noB2 = drop((f) => f.term === "B2");
  for (const lv of [3, 4] as const) {
    const V = { off: score({ ...inp, translated: true }, lv, cal), noGenre: score(noB2, lv, cal, { genreValue: -99 }), noStyle: score(noB2, lv, cal, { styleValue: -99 }), all: score(noB2, lv, cal) };
    for (const [k, s] of Object.entries(V)) row.v[k + lv] = s.p;
    if (lv === 4) { row.styleTail = V.all.style && !V.all.style.short ? V.all.style.tail : null; row.genreTail = V.all.genre && !V.all.genre.short ? V.all.genre.tail : null; }
  }
  out.push(row);
}
writeFileSync(M + "rows.json", JSON.stringify(out));
const g = (k: string) => out.filter((r) => r.g === k);
for (const k of ["H", "A", "B"]) console.log(k, g(k).length, "앞부분", med(g(k).map((r) => r.head)), "실시", med(g(k).map((r) => r.emb)), "청구항", med(g(k).map((r) => r.claims)), "| 문체 위치", med(g(k).filter((r) => r.styleTail != null).map((r) => r.styleTail))?.toFixed(3), g(k).filter((r) => r.styleTail != null).length, "이탈도", med(g(k).filter((r) => r.genreTail != null).map((r) => r.genreTail))?.toFixed(3), g(k).filter((r) => r.genreTail != null).length);
const names: any = { off: "① 지금(모두 끔)", noGenre: "② 이탈도만 끔", noStyle: "③ 문체지표만 끔", all: "④ 모두 켬" };
let seed = 1; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
for (const lv of [4, 3]) for (const k of Object.keys(names)) {
  const hit = (r: any) => +(r.v[k + lv] >= 30), high = (r: any) => +(r.v[k + lv] >= 60);
  const cell = (q: string) => { const x = g(q), n = x.reduce((s, r) => s + hit(r), 0); const [lo, hi] = wilson(n, x.length); return `${n}/${x.length}=${((100 * n) / x.length).toFixed(0)}% [${(100 * lo).toFixed(0)}~${(100 * hi).toFixed(0)}] 높음 ${x.reduce((s, r) => s + high(r), 0)}`; };
  const a = g("A"), h = g("H"), bs: number[] = [];
  const m = (x: any[]) => x.reduce((s, r) => s + hit(r), 0) / x.length;
  const res = (x: any[]) => x.map(() => x[Math.floor(rnd() * x.length)]);
  for (let i = 0; i < 2000; i++) bs.push(m(res(a)) - m(res(h))); bs.sort((x, y) => x - y);
  console.log(`강도${lv} ${names[k]} | H ${cell("H")} | A ${cell("A")} | B ${cell("B")} | A−H ${(100 * (m(a) - m(h))).toFixed(0)}%p [${(100 * bs[50]).toFixed(0)},${(100 * bs[1949]).toFixed(0)}]`);
}
