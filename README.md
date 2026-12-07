# PDF_OA — Patent AIDE 통지서 학습 데이터

[Patent AIDE](https://github.com/kklique/patent-aide)가 실제 의견제출통지서로 기재요건 규칙·통합 기재요건 지침을 점검·보정할 때 쓰는 **데이터 저장소**입니다. 소스 코드는 patent-aide에 있습니다.

- 대상: 심사관이 발송한 의견제출통지서 목록(월별 엑셀, 제42조 등 기재요건 거절이유 포함) — 2025년 1월분부터
- 공개공보 PDF와 통지서 PDF는 **저장하지 않습니다**(1개월 약 16GB). 공보는 서비스와 같은 인식 경로로 옮긴 **글**만 남기고, 원본이 필요하면 출원번호로 KIPRIS에서 다시 받습니다.
- 비공개 자료: KIPRIS Plus 이용약관상 재배포 금지 — 공개 저장소로 바꾸거나 외부에 공유하지 않습니다.

## 구조

```
notices/<set>/            예: notice-2501-v1 = 2025년 1월 발송분
  list.jsonl              엑셀 행(출원번호·발송번호·관련 법조항)과 셋 안 ID
  manifest.jsonl          수집한 출원(ID·출원번호·IPC·분야)
  skipped.jsonl           공개공보가 없어 건너뛴 출원과 사유
  raw.jsonl.gz            통지서 원자료(KIPRIS additionRejectInfo, 출원마다 모든 통지)
  records.jsonl.gz        거절이유 단위 기록(조문·청구항·본문·우리 점검 결과)
  rules.jsonl.gz          우리 규칙이 낸 통지서 초안 근거
  ours.jsonl.gz           우리 기재요건 후보 근거
  texts.tar.gz.partNN     공보 글 묶음(45MB씩) — 합치기: cat texts.tar.gz.part* | tar xz
```

## 만드는 법(patent-aide에서)

```
KIPRIS_API_KEY=… bash eval/notice/run-month.sh notice-2501-v1 eval/data/notice-list-2501.json N2501-
```

공보 PDF는 200건씩 받아 글로 옮긴 뒤 바로 지우고, 끝나면 통지서 본문·규칙 대조를 거쳐 이 저장소의 `notices/<set>/`에 넣고 커밋합니다.
