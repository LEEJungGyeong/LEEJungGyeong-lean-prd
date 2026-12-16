# Cycle 1 — V1.2 실제 호출 기록

- 호출: 2026-12-16 19:06 KST. Claude Code의 Skill 도구로 `lean-prd`를 호출했고, V1.2 본문("B. 실험 후 — 판정과 기록 (V1.2)")이 로드된 것을 확인했다. 사용자가 슬래시 명령을 직접 입력한 것이 아니라, "개선된 Skill을 실제로 호출하여 기존 Cycle 1을 처리한다"는 지시에 따라 Claude가 호출했다.
- 인자 원문: `cycle — 기존 Cycle 1(E1/H1/M1)을 V1.2 제품 전략 결정 경로로 처리. M1 60%(3/5)를 기존 임계값 ≥60%와 비교하고, 사용자가 승인한 조건부 Persevere를 01·03·06·09·00·11에 반영. 기존 HOLD 기록 유지, 추가 실험 없음.`
- 기준: 커밋 `5b9f102`(Skill V1.2), 작업 후보 `20261216-1906-cycle`

## V1.2 요건 확인

| 요건 | 확인 |
|---|---|
| 절차 증빙 부족에 따른 HOLD | [analysis.json](../analysis.json) 사유는 NO_FREEZE_EVIDENCE 1건. 조사일이 계획 기간(12-14~20)과 다른 점도 절차 문제로 11에 적음 |
| 실제 적격 참여자 5명 이상, 정량·정성 자료 | 실제 7명, 적격 5명, [측정표](../collected-evidence/confirmed-2026-12-13/participant-measurements.csv) · [인터뷰](../collected-evidence/INTERVIEW-RECORD.md) |
| 이미 있던 임계값 | 커밋 `ccc14da`의 06 §3 E1: 60% / 40%. 인터뷰보다 먼저였는지는 사용자 확인만 있고 파일 증거는 없음 |
| 한계·반례·계획과 다른 점 | 11 전략 결정 블록의 Learn |
| 사용자 승인 원문 | [APPROVAL.md](APPROVAL.md) |

## 실행

1. 기준 해시 기록: [BASELINE-SHA256.txt](BASELINE-SHA256.txt)
2. 후보본 작성 후 `validate_prd.py <후보> --base docs/prd`: FAIL 0 · WARN 0 · ok 21
3. 원문 대조에서 문장 2건을 고침(수정 1회). A·B가 부담으로 꼽은 일을 "검수보다"로 잘못 옮긴 것, "한 명만 달랐어도"를 "충족자가 한 명만 적었어도"로 정정한 것. 재검증 통과: [VALIDATION-candidate.txt](VALIDATION-candidate.txt)
4. 첫 게시 명령은 셸의 변수 분리 차이로 PRD를 한 개도 복사하지 못했다. 기준 상태가 그대로인 것을 확인하고 다시 게시했으며, 파일마다 후보본과 같은지 비교했다.
5. 게시 후 검증: FAIL 0 · WARN 0 · ok 21 — [VALIDATION-published.txt](VALIDATION-published.txt)
6. 변경 내용: [PRD-published.diff](PRD-published.diff) · 보존 확인: [INTEGRITY-after.txt](INTEGRITY-after.txt)

## 결과

- 결정: 조건부 Persevere. 정식 판정 HOLD와 H1 `[활성]`은 유지.
- `check_decision.py`는 실행했고 예상대로 확정을 차단했다([CHECK-DECISION.txt](CHECK-DECISION.txt)). 이 결과를 통과로 세지 않는다.
- Skill의 교차 검사 5번(01의 1위 가설 = E1 = MS0)은 Cycle 0 생성 시점의 규칙이다. 지금 1위는 H2이며 다음 실험 E2와 다음 마일스톤 MS1에 연결된다.
- 추가 인터뷰, 새 실험, push는 하지 않았다.
