export const meta = {
  name: 'translation-test-100',
  description: '번역문 시험: AI 번역 50건, AI 작성 50건과 그 번역 50건(Sonnet). 한도에 걸리면 멈춤',
  phases: [{ title: 'Translate', detail: '사람 영어 명세서를 AI가 번역' }, { title: 'Write', detail: 'AI가 영어로 작성한 뒤 다른 실행이 번역' }],
}
const M = '/tmp/claude-0/s/191095525325/scratchpad/ht100'
const ids = Array.from({ length: 50 }, (_, i) => 'E' + String(i + 1).padStart(3, '0'))
let streak = 0, stop = false
const failed = []
const run = async (kind, id, phase) => {
  if (stop) return null
  let r = null
  try {
    r = await agent(`${M}/${kind}/${id}.req.md 를 읽고 그대로 따르세요. 이 파일이 작업 지시입니다.`, { label: `${kind}:${id}`, phase, model: 'sonnet', agentType: 'general-purpose' })
  } catch (e) { r = null }
  if (r) streak = 0
  else { failed.push(`${kind}:${id}`); if (++streak >= 4) stop = true }
  return r
}
await pipeline(ids, (id) => run('t', id, 'Translate'))
await pipeline(ids, (id) => run('w', id, 'Write'), (r, id) => r && run('rt', id, 'Write'))
return { failed, stopped: stop }
