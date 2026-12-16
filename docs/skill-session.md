# Claude Code Skill 호출 기록

## DemandLab 최초 PRD 생성 — V1

- 2026-12-12~13(KST), Claude Code에서 사용자 명령: `/lean-prd`. 기준 `e8e004c`, generate 모드.
- 입력 요약: 소규모 상품 리뷰단 운영자가 초안을 수합하고 보완을 요청하는 과정에 DemandLab을 적용한다. 기존 제품 코드 요약, 구현과 미확인 기능, 고정 제약 및 질문별 답변은 입력 자료에 보존했다. 되물음은 0개였다. 고객·상황, 구현 범위, 자원 제약, 첫 모집, 도입 우려의 답변은 고정 입력으로 이미 제공됐다.
- 최초 12개 작성 후 정의되지 않은 Pivot ID 참조를 포함한 형식·교차 참조를 한 차례 수정했다. 생성 최종 검증 exit 0, FAIL 0, WARN 1(사람 검토 메모 작성 전).
- [입력 및 고정 답변](../evals/cases/I3-S01-demandlab.md) · [실제 실행·질문별 답변](../evals/results/I3/S01/final/RUN-RECORD.md) · [최초→최종 diff](../evals/results/I3/S01/final/logs/initial-to-final.diff)

## Cycle 1 — V1과 V1.1

- 2026-12-16(KST), Claude Code에서 사용자가 `/lean-prd cycle` 호출. V1 실행은 실제 조사 자료의 사전 동결 증빙 누락으로 HOLD였다. 기존 결정 검사 경로가 11 후보 게시를 차단했다. [V1 실행 증빙](../experiments/cycle-1/cycle-run-2026-12-16/CYCLE-RECORD.md)
- 같은 날 V1.1 `531f37a`에서 사용자가 `/lean-prd cycle` 재호출. E1/H1/M1, 기존 HOLD 분석과 실제 인터뷰 자료를 사용했다. 사용자 응답은 12월 13일 조건부 전략 판단 및 Learn 재확인, 11 게시 승인, E1-r2 미실행 보존이었다. [사용자 승인 인용](../experiments/cycle-1/cycle-run-2026-12-16-v1.1/APPROVAL.md)
- Claude는 11 요약 행과 Cycle 1 블록을 게시했다. 후보·게시 검증 모두 exit 0, 21 통과·실패 0·경고 0이었다. 실행 당시 formal HOLD, H1 활성, MS0 Go 차단이 유지됐다. [재호출·명령·로그](../experiments/cycle-1/cycle-run-2026-12-16-v1.1/CYCLE-RECORD.md) · [게시 diff](../experiments/cycle-1/cycle-run-2026-12-16-v1.1/PRD-published.diff)

## Cycle 1 — V1.2

- 2026-12-16 19:06(KST), V1.2 `5b9f102`. 사용자가 "개선된 Skill을 실제로 호출하여 기존 Cycle 1을 처리한다"고 지시했고, Claude가 Skill 도구로 `lean-prd`를 `cycle` 인자와 함께 호출했다.
- 되물음은 0개였다. 결정(조건부 Persevere), 갱신할 문서, 보존할 기록을 사용자가 미리 승인했다. [승인 원문](../experiments/cycle-1/cycle-run-2026-12-16-v1.2/APPROVAL.md)
- M1 60%(3/5)를 기존 기준 60% 이상과 비교하고 00·01·03·04·06·09·11을 갱신했다. 정식 판정 HOLD와 H1 활성 상태는 유지했다. 후보와 게시 검증 모두 21 통과·실패 0·경고 0이었다. [실행 기록](../experiments/cycle-1/cycle-run-2026-12-16-v1.2/CYCLE-RECORD.md) · [PRD diff](../experiments/cycle-1/cycle-run-2026-12-16-v1.2/PRD-published.diff) · [Before/After](../review/i8-v1.2-strategy/BEFORE-AFTER.md)

## 다른 아이디어로 생성 — V1

- 같은 Skill(`e8e004c`)로 제품과 무관한 아이디어 두 개를 생성했고 각각 12개 파일이 나왔다.
- 친구 4명의 메뉴 결정: [질문·답과 실행 기록](../evals/results/I3/S02/final/RUN-LOG.md) · [PRD](../evals/results/I3/S02/final/)
- 방송 시청자 참여 게임: [질문·답과 실행 기록](../evals/results/I3/S03-r2/final/RUN-LOG.md) · [PRD](../evals/results/I3/S03-r2/final/)
