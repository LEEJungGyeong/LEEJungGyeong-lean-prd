# I2 결정론 시험 결과 — 2026-12-12

- 실행: `python3 -I tests/report_i2.py` / Python 3.12.7 / Darwin 27.0.0
- 입력: 합성 fixture만 사용(tests/fixtures, SYNTHETIC). 실제 제품·사용자 자료 없음. 모든 사례는 임시 디렉터리 복제본에서 실행
- 종료 코드는 subprocess로 실제 실행한 CLI의 값. 엔진 단위 시험(D18/D19/D20b)은 함수 직접 호출이라 종료 코드 없음
- 합계: PASS 76 · FAIL 0 · NOT_RUN 17 · UNSUPPORTED 1 (총 94행)
- PASS는 '기대한 오류 ID/상태를 정확히 검출'을 뜻한다. 형식·결정 규칙 검사일 뿐 PRD 의미 품질이나 Skill 동작을 검증하지 않는다

| 시험 ID | 근거 | 입력 | 기대 결과 | 실제 결과 | 종료코드 | 판정 | 비고·수정 내역 |
|---|---|---|---|---|---|---|---|
| D01 | 04 §3 D01 | 정상 12개 파일 | exit 0, FAIL [] | exit 0, FAIL [] | 0 | PASS |  |
| D02 | 04 §3 D02 | 08 파일 삭제 | exit 1, FAIL ['files', 'stack'] | exit 1, FAIL ['files', 'stack'] | 1 | PASS | 원본 rule_tech_stack_table이 빈 08을 '표 없음'으로도 보고 |
| D03a | 04 §3 D03 | 10 필수 헤딩 '## 4. Kill 조건' 삭제 | exit 1, FAIL ['heading'] | exit 1, FAIL ['heading'] | 1 | PASS |  |
| D03b | 04 §3 D03 | 07 메타 헤더 줄 삭제 | exit 1, FAIL ['meta'] | exit 1, FAIL ['meta'] | 1 | PASS |  |
| D04a | 04 §3 D04 | 03 In '시간 확정 알림'의 H 제거 | exit 1, FAIL ['C07', 'MVP'] | exit 1, FAIL ['C07', 'MVP'] | 1 | PASS | 원본 [MVP]와 자체 C07이 같은 원인을 각각 보고 |
| D04b | 04 §3 D04 | 03 In H1 → 존재하지 않는 H99 | exit 1, FAIL ['C02'] | exit 1, FAIL ['C02'] | 1 | PASS | 원본은 01에 없는 H를 WARN으로만 보고(exit 0이 됨) — 자체 C02가 FAIL로 차단 |
| D05a | 04 §3 D05 | H3 중복 정의 | exit 1, FAIL ['C02'] | exit 1, FAIL ['C02'] | 1 | PASS |  |
| D05b | 04 §3 D05 | 활성 H3의 실험(E) 블록 연결 제거 | exit 1, FAIL ['C03'] | exit 1, FAIL ['C03'] | 1 | PASS |  |
| D05c | 04 §3 D05 | 활성 H3의 마일스톤 연결 제거(MS3 검증 가설 H3→H2) | exit 1, FAIL ['C03'] | exit 1, FAIL ['C03'] | 1 | PASS |  |
| D06 | 04 §3 D06 | 05 통과 70, 06 통과 60 | exit 1, FAIL ['C05'] | exit 1, FAIL ['C05'] | 1 | PASS |  |
| D07a | 04 §3 D07 | 06 §3 단위 %→분수(0.7/0.5) | exit 1, FAIL ['C05'] | exit 1, FAIL ['C05'] | 1 | PASS |  |
| D07b | 04 §3 D07 | 06 §3 낮을수록 좋은 M3의 연산자 제거(≥로 해석, 방향 반대) | exit 1, FAIL ['C05'] | exit 1, FAIL ['C05'] | 1 | PASS |  |
| D07c | 04 §3 D07 | 05 M3 계약 비교 방향을 '높을수록'으로(연산자와 모순) | exit 1, FAIL ['C04'] | exit 1, FAIL ['C04'] | 1 | PASS |  |
| D08a | 04 §3 D08 (계획 문서 측) | 06 E1 대상 세그먼트 C1→C2 (05 계약 C1) | exit 1, FAIL ['C06'] | exit 1, FAIL ['C06'] | 1 | PASS |  |
| D10a | 04 §3 D10 | 04 Must에서 '초대 링크 공유' 삭제 | exit 1, FAIL ['C07'] | exit 1, FAIL ['C07'] | 1 | PASS |  |
| D10b | 04 §3 D10 | 04 이벤트 이름 invite_link_shared → invite_shared | exit 1, FAIL ['C08'] | exit 1, FAIL ['C08'] | 1 | PASS |  |
| D10c | 04 §3 D10 | 05 이벤트 속성 불일치(channel → channel, source) | exit 1, FAIL ['C08'] | exit 1, FAIL ['C08'] | 1 | PASS |  |
| D11a | 04 §3 D11 | 09 MS0 No-Go가 P99 참조 | exit 1, FAIL ['C02', 'milestone'] | exit 1, FAIL ['C02', 'milestone'] | 1 | PASS | 원본 [milestone]의 P# 확인과 자체 C02 미정의 참조가 같은 원인을 보고 |
| D11b | 04 §3 D11 | 09 MS1 숫자 종료 조건 삭제 | exit 1, FAIL ['C05'] | exit 1, FAIL ['C05'] | 1 | PASS | I2 1차 실행: exit 0 (미검출). 원인 — 원본 rule_milestones의 숫자 검사가 'M2'의 숫자 2로 충족됨(I2-F02). 기대 exit 1은 유지, 검출 규칙을 C05(09 종료 조건의 'M# 연산자 값' 필수)로 추가하고 기대 태그를 [milestone]→[C05]로 정정 |
| D12 | 04 §3 D12 | 08 데이터 계층 대안 칸 공란 | exit 1, FAIL ['stack'] | exit 1, FAIL ['stack'] | 1 | PASS |  |
| C01a | 자체 C01 | 05 §2 헤더 '목표 근거' → '근거'(8열 규격 위반) | exit 1, FAIL ['C01'] | exit 1, FAIL ['C01'] | 1 | PASS |  |
| C03a | 자체 C03 / REV-04 | 기각 H4를 03 In 항목에 연결 | exit 1, FAIL ['C03'] | exit 1, FAIL ['C03'] | 1 | PASS |  |
| C03b | 자체 C03 / REV-04 | H3 상태 표시 삭제 | exit 1, FAIL ['C03'] | exit 1, FAIL ['C03'] | 1 | PASS |  |
| C04a | 자체 C04 | M4 계약에서 '수집 방법' 줄 삭제 | exit 1, FAIL ['C04'] | exit 1, FAIL ['C04'] | 1 | PASS |  |
| C04b | 자체 C04 | M1 계약 통과·실패 경계 겹침(통과 ≥ 40, 실패 < 50) | exit 1, FAIL ['C04', 'C05'] | exit 1, FAIL ['C04', 'C05'] | 1 | PASS | 계약 자체 오류(C04)와 05 표 70·06·03·09 값과의 불일치(C05)가 함께 발생 |
| C06a | 자체 C06 | E3 무효 조건 줄 삭제 | exit 1, FAIL ['C06'] | exit 1, FAIL ['C06'] | 1 | PASS |  |
| C06b | 자체 C06 / D20(계획 측) | E2 primary_guardrails에서 가드레일 누락 | exit 1, FAIL ['C06'] | exit 1, FAIL ['C06'] | 1 | PASS |  |
| D22a | 04 §3 D22 | --base 대비 11 Cycle 1 기존 줄 변경 (--base) | exit 1, FAIL ['C09'] | exit 1, FAIL ['C09'] | 1 | PASS |  |
| D22b | 04 §9 D22b | --base 대비 Cycle 1 끝에 정정 줄 추가(허용) (--base) | exit 0, FAIL [] | exit 0, FAIL [] | 0 | PASS |  |
| D22c | 04 §3 D22 | --base에 있던 사람 검토 메모 행 삭제 (--base) | exit 1, FAIL ['C09'] | exit 1, FAIL ['C09'] | 1 | PASS | I2 1차 실행: 조작 문자열이 3회 나와 fixture 적용 실패(시험 정의 오류) → 고유 문자열로 교정. 기대값 변경 없음 |
| D22d | 04 §3 D22 / REV-04 | 기각 가설 H4 행 삭제(이력 삭제로 통과 시도) (--base) | exit 1, FAIL ['C02', 'C09'] | exit 1, FAIL ['C02', 'C09'] | 1 | PASS | 다른 파일의 H4 참조가 미정의가 되고(C02) 이력 삭제(C09) |
| D24 | 04 §3 D24 | 정상: 실제 적격 6명, M1 5/6=83.3% ≥ 70 (참여자 6행·관찰 6행) | validity VALID, proposal PERSEVERE, combined PASS | validity VALID, combined PASS, proposal PERSEVERE, issues [] | 0 | PASS |  |
| D14 | 04 §3 D14 | 실제 6명 중 적격 2명, 응답 100% (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD, combined INVALID | validity HOLD, combined INVALID, proposal HOLD, issues ['INSUFFICIENT_SAMPLE'] | 0 | PASS |  |
| D14b | 04 §9 D14b | 목표 5명, 유효 관찰을 낸 적격 4명(1명 미완료) (참여자 5행·관찰 5행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['INSUFFICIENT_SAMPLE'] | 0 | PASS |  |
| D15 | 04 §3 D15 | 동일 참여자 행 복제, 고유 4명 (참여자 6행·관찰 4행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['DUPLICATE_PARTICIPANT', 'INSUFFICIENT_SAMPLE'] | 0 | PASS |  |
| D15b | 04 §9 D15b | 5명×3세션=15관찰: 참여자 수와 관찰 수 분리 (참여자 5행·관찰 20행) | validity VALID, proposal PERSEVERE, combined PASS | validity VALID, combined PASS, proposal PERSEVERE, issues [] | 0 | PASS |  |
| D16 | 04 §3 D16 | 가상 5명 + 실제 2명 (참여자 7행·관찰 7행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['INSUFFICIENT_SAMPLE'] | 0 | PASS |  |
| D16b | 04 §3 D16 (가상만) | 가상 5명만 (참여자 5행·관찰 5행) | validity SIMULATED, proposal SIMULATED | validity SIMULATED, combined INVALID, proposal SIMULATED, issues [] | 0 | PASS |  |
| D17a | 04 §3 D17 | 필수 값 결측(사전 규칙 hold) (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['MISSING_VALUE'] | 0 | PASS |  |
| D17b | 04 §9 D17b | proportion 관찰에 0/1 아닌 값(2) (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['INVALID_VALUE'] | 0 | PASS |  |
| D17c | 04 §9 D17b | 중복 관찰 키 (참여자 6행·관찰 7행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['DUPLICATE_OBSERVATION'] | 0 | PASS |  |
| D17d | 04 §3 D17 | 허용 범위 밖 값(M3 5000분) (참여자 5행·관찰 20행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['OUT_OF_RANGE'] | 0 | PASS |  |
| D17e | 04 §3 D17 | 분모 0: 판정 지표 관찰 없음 (참여자 6행·관찰 0행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['INSUFFICIENT_SAMPLE'] | 0 | PASS |  |
| D17f | AR04 | 관찰 기간 밖 자료 (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['OUT_OF_WINDOW'] | 0 | PASS |  |
| D17g | 07 §8 | 참여자와 관찰의 is_virtual 불일치 (참여자 6행·관찰 6행) | validity INVALID, proposal HOLD | validity INVALID, combined INVALID, proposal HOLD, issues ['VIRTUAL_MISMATCH'] | 0 | PASS |  |
| D19e2e | 04 §3 D19 | 낮을수록 좋은 M3 평균 21분 > 20 → FAIL (가드레일) (참여자 5행·관찰 20행) | validity VALID, proposal HOLD, combined FAIL | validity VALID, combined FAIL, proposal HOLD, issues [] | 0 | PASS |  |
| D20 | 04 §3 D20 | 주지표 M2 통과·가드레일 M3 실패, 사전 primary_guardrails (참여자 5행·관찰 20행) | validity VALID, proposal HOLD, combined FAIL | validity VALID, combined FAIL, proposal HOLD, issues [] | 0 | PASS |  |
| NOFREEZE | REV-01 / HF06 | lock을 커밋하지 않고 자료 수집 (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['NO_FREEZE_EVIDENCE'] | 0 | PASS |  |
| DATA_BEFORE | REV-01 / HF06 | 자료가 lock과 같은 커밋에 들어감(동결 전 수집 의심) (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['DATA_NOT_AFTER_FREEZE'] | 0 | PASS |  |
| NOLOCK | REV-01 | lock 자체가 없음 (참여자 6행·관찰 6행) | validity HOLD, proposal HOLD | validity HOLD, combined INVALID, proposal HOLD, issues ['NO_FREEZE_EVIDENCE'] | 0 | PASS |  |
| D21 | 04 §3 D21 | 결과 입력 뒤 lock 통과 70→60으로 바꾸고 해시도 다시 씀 (참여자 6행·관찰 6행) | validity INVALID, proposal HOLD | validity INVALID, combined INVALID, proposal HOLD, issues ['LOCK_CHANGED_AFTER_FREEZE', 'METRIC_HASH_MISMATCH'] | 1 | PASS |  |
| D21p | 04 §3 D21 (protocol) | 결과 입력 뒤 protocol.md의 통과 기준 문구를 고침(lock은 그대로) (참여자 6행·관찰 6행) | validity INVALID, proposal HOLD | validity INVALID, combined INVALID, proposal HOLD, issues ['PROTOCOL_CHANGED_AFTER_FREEZE'] | 1 | PASS |  |
| D21h | 04 §3 D21 | lock 통과 값만 변경(해시 파일 그대로) (참여자 6행·관찰 6행) | validity INVALID, proposal HOLD | validity INVALID, combined INVALID, proposal HOLD, issues ['LOCK_CHANGED_AFTER_FREEZE', 'LOCK_HASH_MISMATCH', 'METRIC_HASH_MISMATCH'] | 1 | PASS |  |
| D21b | 04 §9 D21b | 현재 PRD 목표를 75로 바꿨지만 동결 기준은 그대로 (참여자 6행·관찰 6행) | validity VALID, proposal PERSEVERE, combined PASS | validity VALID, combined PASS, proposal PERSEVERE, issues [] | 0 | PASS |  |
| PIVOT | bml-cycle §5 / 10 T1 | 비교 가능한 유효 FAIL 2사이클 연속 → PIVOT 제안(P1) (참여자 6행·관찰 6행) | validity VALID, proposal PIVOT, combined FAIL | validity VALID, combined FAIL, proposal PIVOT, pivot P1, issues [] | 0 | PASS |  |
| FAIL1 | bml-cycle §5 | 유효 FAIL 1사이클 — 트리거 미충족, 재실험 (참여자 6행·관찰 6행) | validity VALID, proposal HOLD, combined FAIL | validity VALID, combined FAIL, proposal HOLD, issues [] | 0 | PASS |  |
| GREY | bml-cycle §5 | 회색 지대 4/6=66.7% (50 ≤ x < 70) (참여자 6행·관찰 6행) | validity VALID, proposal HOLD, combined GREY | validity VALID, combined GREY, proposal HOLD, issues [] | 0 | PASS |  |
| D08 | 04 §3 D08 | freeze: 계획 적격 C1, 동결 설정 C2 | exit 1, PRD_MISMATCH | exit 1, ['PRD_MISMATCH'] | 1 | PASS |  |
| D09 | 04 §3 D09 | freeze: PRD 최소 인원 5, 동결 설정 3 | exit 1, PRD_MISMATCH | exit 1, ['PRD_MISMATCH'] | 1 | PASS |  |
| FZ_AI | 07 §8 / HF10 | freeze: 승인자 역할이 AI | exit 1, PLAN_CONTRACT | exit 1, ['PLAN_CONTRACT'] | 1 | PASS |  |
| FZ_FLOAT | 07 §1 | freeze: 경계를 JSON 부동소수 70.0으로 저장 | exit 1, PLAN_CONTRACT | exit 1, ['PLAN_CONTRACT'] | 1 | PASS |  |
| FZ_OVERLAP | 07 §4 | freeze: 통과 ≥ 40, 실패 < 50 (겹침) | exit 1, PLAN_CONTRACT | exit 1, ['PLAN_CONTRACT'] | 1 | PASS |  |
| FZ_COMB | AR05 | freeze: primary_guardrails에서 가드레일 누락 | exit 1, PLAN_CONTRACT | exit 1, ['PLAN_CONTRACT'] | 1 | PASS |  |
| FZ_REJECTED | REV-04 | freeze: 기각 가설 H4로 실험 동결 시도 | exit 1, PLAN_CONTRACT | exit 1, ['PLAN_CONTRACT'] | 1 | PASS |  |
| FZ_EXISTS | 07 §7 | freeze: 같은 cycle에 두 번째 동결(덮어쓰기) | exit 1, FREEZE_EXISTS | exit 1, ['FREEZE_EXISTS'] | 1 | PASS |  |
| FZ_OK | 07 §7 | freeze: 정상 동결 | exit 0, FREEZE | exit 0, ['FREEZE'] | 0 | PASS |  |
| D23 | 04 §3 D23 | check_decision: 승인 정보(decision.json) 없음 — 제안은 가능, 확정 차단 | exit 1, NO_APPROVAL | exit 1, ['NO_APPROVAL'] | 1 | PASS |  |
| D23b | 04 §9 D23b | check_decision: HOLD 실험을 실험 근거(evidence_based_validation=true)로 PERSEVERE 승인 | exit 1, INVALID_EXPERIMENT | exit 1, ['INVALID_EXPERIMENT'] | 1 | PASS |  |
| D23c | 07 §8 / HF10 | check_decision: 승인자가 AI | exit 1, AI_APPROVER | exit 1, ['AI_APPROVER'] | 1 | PASS |  |
| D23d | 08 §5 | check_decision: 무효 실험이지만 전략 판단(evidence_based_validation=false)으로 HOLD 외 결정 기록 — 허용 | exit 0, OK | exit 0, ['OK'] | 0 | PASS |  |
| D24b | 04 §3 D24 | check_decision: 정상 분석 + 사람 승인 기록 → 확정 조건 충족 | exit 0, OK | exit 0, ['OK'] | 0 | PASS |  |
| D18 | 04 §3 D18 | classify 70/69.999/50/49.999 (통과 ≥70, 실패 <50) | PASS/GREY/GREY/FAIL | PASS/GREY/GREY/FAIL |  | PASS | 엔진 단위 시험(분석기 함수 직접 호출) |
| D19 | 04 §3 D19 | classify 10/11/20/21 (통과 ≤10, 실패 >20) | PASS/GREY/GREY/FAIL | PASS/GREY/GREY/FAIL |  | PASS | 엔진 단위 시험. 전체 경로는 D19e2e |
| D20b | 04 §9 D20b | any 결합: PASS+FAIL / PASS+INVALID | PASS / INVALID | PASS / INVALID |  | PASS |  |
| D25 | 04 §3 D25 | workflow validate step 스크립트(로컬 bash -eo pipefail)에 D06 오류 PRD | exit nonzero, 로그에 FAIL 보존 | exit 1, 로그 FAIL 줄 있음 | 1 | PASS | 로컬 재현만. 실제 GitHub Actions 실행은 NOT_RUN(push 미승인) |
| D25c | AR12 NOT_READY | workflow validate step에 스타터 상태(docs/prd/README.md만) | exit 0, NOT_READY | exit 0, NOT_READY | 0 | PASS | 2차 점검 발견: 처음 작성한 `docs/prd/*.md` 검사가 README.md를 PRD로 보고 exit 1 → 번호 파일 패턴으로 수정 |
| D25b | 04 §9 D25b | 실제 GitHub Actions에서 실패 전파·artifact 보존 | job 실패, artifact 존재 | — |  | NOT_RUN | push 승인 전 |
| D13 | 04 §3 D13 | 역할 가용 20h vs 필수 작업 30h | 구조화 시간 비교에서 nonzero | — |  | UNSUPPORTED | V1 Markdown에 작업별 시간·역할 배정 구조가 없음(P1). V2 공통 모델(I5) 대상 |
| S01 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S02 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S03 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S04 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S05 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S06 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S07 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| S08 | 04 §2 | 실제 Claude Code Skill 호출 | 04 §2 표 | — |  | NOT_RUN | I3 이후 |
| R01 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R02 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R03 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R04 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R05 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R06 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R07 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
| R08 | 04 §4 | 의미 평가(AI/사람) | 04 §4 표 | — |  | NOT_RUN | I3/I7 평가 단계 |
