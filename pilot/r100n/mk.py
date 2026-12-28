import json,glob,os,collections
N="/tmp/claude-0/s/191095525325/scratchpad/r100n/"
for f in glob.glob(N+"b/*"):
    a=open(f).read(); b=open(f.replace("/b/","/h/")).read(); assert a.split("</document>")[0]==b.split("</document>")[0]; assert "\n<rule_findings>\n" in b and "\n<rule_findings>\n" not in a
st=json.load(open(N+"strata.json")); L=collections.defaultdict(list)
for i in sorted(st): L[st[i]].append(i)
order=[i for _,_,i in sorted(((j+.5)/len(v),k,i) for k,v in L.items() for j,i in enumerate(v))]
def ok(v,i):
    try: return isinstance(json.load(open(N+f"r{v}/{i}.R.json"))["items"],list)
    except Exception: return False
SKIP={"N2502-0459"}  # 안전장치가 막은 문서: 다시 시도하지 않고 두 방식 모두에서 뺀다
LIST=[v+i[1:] for n,i in enumerate(order) for v in ("bh" if n%2 else "hb") if i not in SKIP and not ok(v,i)]
open(N+"wf.js","w").write("""export const meta = {
  name: 'r-handoff-new100',
  description: '처음 보는 100건에 지금 방식·인계표 방식을 각각 실행(남은 %d회, 한도에 걸리면 바로 멈춤)',
  phases: [{ title: 'Run', detail: '문서 한 건·질문문 한 판씩 Sonnet으로 실행' }],
}
const LIST = %s
const S = '%s'
let next = 0, streak = 0, stop = false, done = 0
const failed = []
async function worker() {
  while (!stop && next < LIST.length) {
    const x = LIST[next++], v = x[0], id = 'N' + x.slice(1)
    let r = null
    try {
      r = await agent(`먼저 ${S}/HOW.md 를 읽고 그대로 따르세요.\\n요청 파일: ${S}/${v}/${id}.R.req.md\\n출력 파일: ${S}/r${v}/${id}.R.json`, { label: x, phase: 'Run', model: 'sonnet', agentType: 'general-purpose' })
    } catch (e) { r = null }
    if (r) { streak = 0; done++; if (done %% 30 === 0) log(`${done}/${LIST.length} 완료`) }
    else { failed.push(x); if (++streak >= 4) stop = true }
  }
}
await parallel(Array.from({ length: 8 }, () => worker))
return { done, failed, notStarted: LIST.length - next }
"""%(len(LIST),json.dumps(LIST),N[:-1])); print("남은 실행",len(LIST),"요청 최대",max(os.path.getsize(f) for f in glob.glob(N+"b/*"))//1000,"KB")
