// 분석 결과 저장: 사람 번역문(전체 문서), B집단(발췌)
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { analyze, scoreInput } from "/home/user/patent-aide/src/core/analyze";
import { ingestText } from "/home/user/patent-aide/src/core/ingest/text";
import { recognize } from "/home/user/patent-aide/src/core/structure";
import { load } from "/home/user/patent-aide/tests/regression/pilot";
const M = "/tmp/claude-0/s/191095525325/scratchpad/ht100/";
const set = process.argv[process.argv.indexOf("--set") + 1];
const lines = (p: string) => readFileSync(p, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const out: any[] = [];
const keep = (id: string, inp: any, extra = {}) => out.push({ id, ...extra, input: { ...inp, disclosedParagraphs: [...inp.disclosedParagraphs], modules: inp.modules.map((m: any) => ({ module: m.module, status: m.status, checked: m.checked, findings: m.findings.map((f: any) => ({ id: f.id, module: f.module, type: f.type, term: f.term, group: f.group, strength: f.strength, rawScore: f.rawScore, source: f.source, details: f.details, locations: f.locations.map((l: any) => ({ ref: l.ref })) })) })) } });
if (set === "B") {
  for (const x of JSON.parse(readFileSync(M + "src/docs2.json", "utf8"))) {
    const doc = recognize(ingestText(readFileSync(M + `rt/${x.id}.ko.txt`, "utf8"), x.id + ".txt")).doc;
    doc.meta.ipc = [x.ipc];
    keep(x.id, scoreInput(await analyze(doc)));
  }
} else {
  const R = "/home/user/patent-aide/eval/datasets/" + set;
  for (const x of lines(R + "/manifest.jsonl")) {
    const f = [`${R}/human/${x.id}.pdf`, `/home/user/pdf_archive/${set}/human/${x.id}.pdf`].find(existsSync)!;
    try {
      const doc = await load(f);
      doc.meta.ipc = [x.ipc];
      keep(x.id, scoreInput(await analyze(doc)), { foreign: x.priority_countries.some((c: string) => c !== "대한민국"), field: x.field });
    } catch (e) { console.log("실패", set, x.id, String(e).slice(0, 80)); }
  }
}
writeFileSync(`${M}in-${set}.json`, JSON.stringify(out));
console.log(set, out.length);
