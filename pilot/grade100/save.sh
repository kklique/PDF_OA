#!/bin/bash
D=/home/user/pdf_oa/pilot/grade100; M=/tmp/claude-0/s/191095525325/scratchpad/grade100; mkdir -p $D/rb $D/rv
cp $M/*.py $M/PLAN.md $M/save.sh $D/; cp $M/rb/*.json $D/rb/ 2>/dev/null; cp $M/rv/*.json $D/rv/ 2>/dev/null
cd /home/user/pdf_oa && git add pilot/grade100 && git diff --cached --quiet && exit 0
git commit -qm "신뢰 등급·재검증 시험 저장: $(ls $D/rb | wc -l)+$(ls $D/rv | wc -l)건" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01GgBYs3U97jZDzQHvJ1Va3o" && git push -q origin HEAD:main && git log --oneline -1
