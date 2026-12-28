#!/bin/bash
# 끝난 결과를 비공개 저장소(PDF_OA)에 올린다
D=/home/user/pdf_oa/pilot/r100n; mkdir -p $D/rb $D/rh
cp /tmp/claude-0/s/191095525325/scratchpad/r100n/{PLAN.md,HOW.md,strata.json,mk.py,sample.py,pick.py,save.sh} $D/; cp /tmp/claude-0/s/191095525325/scratchpad/r100n/rb/*.R.json $D/rb/ 2>/dev/null; cp /tmp/claude-0/s/191095525325/scratchpad/r100n/rh/*.R.json $D/rh/ 2>/dev/null
cd /home/user/pdf_oa && git add pilot/r100n && git diff --cached --quiet && exit 0
git commit -qm "인계표 확인 시험 중간 저장: $(ls $D/rb | wc -l)+$(ls $D/rh | wc -l)건" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01GgBYs3U97jZDzQHvJ1Va3o" && git push -q origin HEAD:main && git log --oneline -1
