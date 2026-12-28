// 규칙 후보 세 가지를 좁은 조건으로 뽑는다(2025년 2·3월 통지 대조용, 서비스 코드 아님)
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { ingestText } from "/home/user/patent-aide/src/core/ingest/text";
import { recognize } from "/home/user/patent-aide/src/core/structure";
import { refUses, sameComponent, signList } from "/home/user/patent-aide/src/core/modules/a3_figures";
import { bodyParagraphs } from "/home/user/patent-aide/src/core/modules/context";
const [m, k, n] = [process.argv.at(-3)!, +process.argv.at(-2)!, +process.argv.at(-1)!];
const dir = `/home/user/patent-aide/eval/data/texts/notice-${m}-v1/`;
const sq = (s: string) => s.replace(/\s+/g, "");
const out: string[] = [];
readdirSync(dir).sort().forEach((f, idx) => {
  if (idx % n !== k) return;
  const doc = recognize(ingestText(readFileSync(dir + f, "utf8"), f)).doc;
  const id = f.slice(0, -4);
  // ① 설명의 부호 충돌: 같은 부호가 서로 다른 구성(서수까지 다름)에 쓰임. 몇 번씩 쓰였는지도
  const by = new Map<string, Map<string, number>>();
  for (const u of refUses(bodyParagraphs(doc).filter((p) => p.section !== "background"))) {
    const g = by.get(u.num) ?? new Map<string, number>(); by.set(u.num, g);
    const key = [...g.keys()].find((x) => sq(x) === sq(u.name)) ?? u.name; g.set(key, (g.get(key) ?? 0) + 1);
  }
  const ref: [string, string, number, string, number][] = [];
  for (const [num, g] of by) {
    const names = [...g.entries()].sort((a, b) => b[1] - a[1]);
    const o = names.slice(1).find(([x]) => !sameComponent(names[0][0], x));
    if (o) ref.push([num, names[0][0], names[0][1], o[0], o[1]]);
  }
  // ② 청구항 안의 기호 충돌: 한 청구항에서 같은 괄호 기호가 서로 다른 두 이름에
  const body = sq(bodyParagraphs(doc).map((p) => p.text).join(""));
  const sym: { c: number; s: string; a: string; b: string }[] = [];
  for (const c of doc.claims) {
    const seen = new Map<string, string[]>();
    for (const x of c.text.matchAll(/((?:[가-힣A-Za-z0-9]+\s)?[가-힣A-Za-z][가-힣A-Za-z0-9\-]*)\s?\(\s*([A-Z][a-z]?\d{0,2}'?|\d{1,4}[a-z]?'?)\s*\)/g)) {
      if (/^(I|V|X)+$/.test(x[2]) && x[2].length > 1) continue;
      const nm = x[1].replace(/^(상기|및|또는|와|과|그|각|복수의|적어도|하나의|[가-힣]+(?:에|의|을|를|은|는|이|가|로|와|과|한|된|는|고|며|서|인|도록))\s/, "").trim();
      const l = seen.get(x[2]) ?? []; seen.set(x[2], l); if (!l.some((y) => sq(y) === sq(nm))) l.push(nm);
    }
    for (const [s, l] of seen) for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) {
      const A = l[i].split(" "), B = l[j].split(" ");
      const head = sameComponent(A.at(-1)!, B.at(-1)!);
      const mod = A.length === 2 && B.length === 2 && sq(A[1]) === sq(B[1]) && !sameComponent(A[0], B[0]) && !/^제?\d/.test(A[0] + B[0]);
      // 이름다운 것만: 한글 2글자 이상, 조사·어미로 끝나지 않는 꾸밈말, 두 이름 모두 설명에 두 번 이상 나옴
      const noun = (w: string) => /^[가-힣][가-힣A-Za-z0-9]+$/.test(w) && !/^(상기|하기|각각|내지|또는|또한|및|화학식|수학식|식|성분|단계|실시예|표|도)$/.test(w) && !/(은|는|이|가|을|를|의|에|에서|로|와|과|고|며|되어|하여|한|된|는|뺀|토록|까지|후|각각)$/.test(w);
      const nA = A.at(-1)!, nB = B.at(-1)!;
      if (!noun(nA) || !noun(nB)) continue;
      const cnt = (w: string) => body.split(sq(w)).length - 1;
      const fa = mod ? l[i] : nA, fb = mod ? l[j] : nB;
      if (mod && (!noun(A[0]) || !noun(B[0]))) continue;
      if (cnt(fa) < 2 || cnt(fb) < 2) continue;
      if (!head || mod) { if (!sym.some((z) => z.c === c.no && z.s === s)) sym.push({ c: c.no, s, a: l[i], b: l[j] }); }
    }
  }
  // ③ 겹친 조성: ‘…로 조성된/이루어진/혼합된’에서 잘라 각각 최소합·최대1+나머지최소
  const comp: { c: number; lo: number; third: number; n: number; old: boolean }[] = [];
  for (const c of doc.claims) {
    const parts = c.text.replace(/(\d+(?:\.\d+)?)\s*(?:중량\s?%|wt\s?%)\s*(내지|~|∼)\s*/g, "$1 $2 ").split(/(?:으로|로)\s*(?:조성|이루어|구성|혼합|제조|형성)|단계|;\s*상기/);
    for (const p of parts) {
      const w = [...p.matchAll(/(\d+(?:\.\d+)?)\s*(?:(?:내지|~|∼|-)\s*(\d+(?:\.\d+)?)\s*)?(중량\s?%|wt\s?%)(.{0,9})/g)].filter((x) => +x[1] < 100 && !/^\s*\)?\s*(?:를|을|에|의|당|중|기준|에\s*대|로\s*하여)/.test(x[4])).map((x) => ({ lo: +x[1], hi: +(x[2] ?? x[1]) }));
      if (w.length < 3) continue;
      const lo = w.reduce((a, x) => a + x.lo, 0), third = Math.max(...w.map((x) => lo - x.lo + x.hi));
      if (lo > 100.0001 || third > 100.0001) { comp.push({ c: c.no, lo: +lo.toFixed(2), third: +third.toFixed(2), n: w.length, old: false }); break; }
    }
  }
  out.push(JSON.stringify({ id, claims: doc.claims.length, ref, sym, comp, signs: signList(doc).size }));
});
writeFileSync(`/tmp/claude-0/s/191095525325/scratchpad/rule/${m}.${k}.jsonl`, out.join("\n") + "\n");
