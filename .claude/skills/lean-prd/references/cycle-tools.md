# cycle 도구와 자료 형식 (V1)

cycle 모드에서 `plan.json`·자료 CSV·`decision.json`을 만들 때 읽으세요. 계약 원문은 `design/architecture/07_DATA_CONTRACT.md` §4·§7·§8과 `11_IMPLEMENTATION_CLARIFICATIONS.md` AR03~AR06이며, 이 파일은 V1 스크립트가 실제로 받는 형식을 요약합니다. 실제 예시는 `tests/fixtures/cycle/plan_E1.json`, `plan_E2.json`(합성 시험 자료)을 보세요.

## 1. 흐름

```
protocol.md(사람이 읽는 인용) + plan.json(같은 값) → 사용자 승인(approval) → freeze_experiment.py → git commit(사용자)
→ 자료 수집 → participants.csv, observations.csv → analyze_cycle.py → analysis.json(제안)
→ 정성 검토 → 사용자 결정 → decision.json → check_decision.py → 변경 보호 절차로 PRD 갱신
```

| 스크립트 | 종료 코드 |
|---|---|
| `freeze_experiment.py --source P --experiment E# --out DIR --prd docs/prd` | 0 동결 · 1 계약 위반·PRD 불일치·기존 lock 있음 · 2 호출/경로 오류 |
| `analyze_cycle.py DIR --out DIR/analysis.json --prd docs/prd [--prior A.json ...]` | 0 분석 산출(HOLD/SIMULATED/INVALID 상태 포함) · 1 lock 변조·계약·CSV 구조 오류 · 2 호출/경로 오류 |
| `check_decision.py DIR` | 0 확정 조건 충족 · 1 확정 차단 · 2 호출/경로 오류 |

어느 스크립트도 PRD를 고치거나 git commit을 하지 않습니다. 해시와 commit은 변경 탐지와 시간 순서의 자료일 뿐, 승인이나 자료가 진짜라는 증명은 아닙니다.

## 2. plan.json

- UTF-8 JSON. 중복 키, NaN/Infinity, **부동소수 숫자 금지**: 소수는 문자열(`"70"`, `"0.35"`)로, 인원·횟수는 정수로 씁니다.
- 지원 값: `unit` percent·ratio·minutes·seconds·hours·count·score·krw·days / `observation_unit` participant·review·item·session·`custom:<키>` / `aggregation` proportion·mean·count / `weighting` per_observation·per_participant.
- `pass`/`fail`은 `{"op":"gte","value":"70"}`·`{"op":"lt","value":"50"}`(높을수록 좋음) 또는 `lte`·`gt`(낮을수록 좋음).
- 05 계약 표기와의 대응: `%`→percent, 단위 없음→ratio, `분`→minutes, `초`→seconds, `시간`→hours, `명`·`건`·`회`→count, `점`→score, `원`→krw, `일`→days.

| 위치 | 필수 필드 |
|---|---|
| 최상위 | `schema_version` "1.0", `plan_revision`(정수 ≥1), `product{name,version}`, `segments[{id,label}]`, `hypotheses[{id,status,statement}]`, `metrics[]`, `experiment{}`, `triggers[]`, `kill_rules[]`, `approval{}` |
| hypotheses.status | active / validated / rejected / retired / on_hold. 실험 대상 H는 active만 |
| metrics[] | `id, mode(decision/observe_only), hypothesis_ids, unit, observation_unit, aggregation, weighting(proportion·mean), valid_range{min,max}(집계 결과 범위), observation_range{min,max}(mean의 원관찰 범위), missing_policy(hold/exclude), duplicate_policy(hold), pass, fail`. count는 `count_key` participant/observation |
| experiment | `id, hypothesis_ids, metric_ids, milestone_id, target_segment_ids, min_participants, min_observations_by_metric{M#:정수}`(판정 지표와 같은 키), `observation_window{start_at,end_at}`(시간대 포함 ISO8601, 시작 포함·종료 제외), `out_of_window_policy`(hold/exclude), `eligibility{require_consent,require_completed}`, `combination{kind, primary_metric_ids, guardrail_metric_ids}` |
| combination | `all`/`any`: 두 목록 모두 빈 배열. `primary_guardrails`: 주지표 1개 + 가드레일 ≥1이 판정 지표 집합을 중복 없이 정확히 구성 |
| triggers[] | `id, metric_id, condition(fail/grey), consecutive_cycles, pivot_id` |
| kill_rules[] | `id, description, manual_review_required: true` (자동 Kill 없음) |
| approval | `approved_by_role`(사람 역할, AI 불가), `approved_at` 실제 날짜 YYYY-MM-DD, `approval_ref`(아래 근거 참조 형식. `file:`이면 동결 전에 파일이 있어야 함) |

동결 시 PRD와 대조하는 값(불일치는 `FAIL [PRD_MISMATCH]`, 기준을 바꾸려면 PRD를 변경 보호 절차로 개정·승인하고 `plan_revision`을 올려 다시 동결):
- 05 계약: 단위, 통과/실패 연산자와 값, 관찰 단위, 집계·가중, 허용값 범위(= `valid_range`), `중복·결측 처리`의 결측(보류→hold, 제외→exclude)·중복(보류만 지원), 05 §2 검증 가설(= 지표 `hypothesis_ids`)
- 06 E# 블록: 대상 세그먼트, 최소 참여자, 최소 관찰 수, 결합 종류와 주지표·가드레일 ID, 적격 조건(동의·완료), 무효 조건의 기간 밖 처리(= `out_of_window_policy`), 06 §1 가설·마일스톤, 06 §3 행, 06 §4 시작·종료일(= 관찰 기간, 각 날짜 00:00, 종료 제외)
- 09 해당 MS: 검증 가설에 실험 가설 포함, 종료 조건의 `M# 연산자 값` = 통과 경계
- 10 §2/§3: 이 실험 판정 지표의 트리거 ID 집합, 조건(실패 경계 또는 회색)·연속 횟수·연결 P#가 plan과 같고, P#가 §3에 정의됨
- 문구를 기계 해석할 수 없는 항목은 동결을 막지 않고 `CHECK [HUMAN_REVIEW]`로 출력하며 lock의 `human_checks`에 남긴다(분석·결정 확인 때 다시 표시).
- 같은 배열 안 id 중복(H·M·세그먼트·트리거·Kill)과 존재하지 않는 날짜는 거부한다. 판정 지표의 가설과 실험 가설은 서로 연결되어야 한다.

## 3. 자료 CSV (cycle 디렉터리)

`participants.csv`: `participant_id, segment_id, is_virtual, eligible, eligibility_reason, consent_recorded, completed` — 0/1 값, 참여자 ID 중복 금지, 비식별 ID만.

`observations.csv`: `participant_id, metric_id, observation_id, value, observed_at, is_virtual` — 키 (participant_id, metric_id, observation_id) 중복 금지. proportion 관찰값은 0/1, mean 관찰값은 유한한 수. 관찰 단위가 participant면 참여자당 1개. 참여자와 관찰의 is_virtual가 다르면 INVALID.

사전 규칙에 없는 중복·결측·기간 밖 자료·미정의 ID는 임의로 지우거나 0으로 바꾸지 않고 HOLD입니다. 원자료는 수정하지 않습니다.
- 헤더는 위 열과 정확히 같아야 합니다(중복 열 이름·누락 열·계약에 없는 열 금지). 행마다 필드 수가 헤더와 같아야 합니다. 어기면 `DATA_STRUCTURE` INVALID, exit 1.
- 관찰 단위가 participant인 비율·평균 지표는 적격 참여자마다 관찰 행이 있어야 합니다. 행이 없으면 `missing_policy`대로 처리합니다(hold → `MISSING_OBSERVATION` HOLD). 세션·건 단위와 count 지표는 참여자당 행 수가 사전에 정해지지 않으므로 막지 않고 `NO_OBSERVATION_FOR_PARTICIPANT` 정보로 남깁니다.

## 4. analysis.json 읽는 법

| 필드 | 의미 |
|---|---|
| `validity` | VALID / HOLD / INVALID / SIMULATED. VALID가 아니면 모든 지표 status=INVALID, `combined_status`=INVALID, 제안 HOLD(또는 SIMULATED) |
| `counts` | 전체·고유·실제·가상·실제 적격 수, `min_participants_effective`=max(5, 계획 최소), 지표별 참여자/관찰 수 |
| `metrics[]` | 값(표시용 4자리)과 `value_exact`(분수), n_participants·n_observations, status, reason. 판정은 반올림 전 분수로 |
| `issues[]` | `severity` INVALID/HOLD/INFO와 코드: NO_FREEZE_EVIDENCE, DATA_NOT_AFTER_FREEZE, LOCK_CHANGED_AFTER_FREEZE, LOCK_HASH_MISMATCH, PROTOCOL_CHANGED_AFTER_FREEZE(동결 시 protocol.md 해시와 다름), DUPLICATE_PARTICIPANT, DUPLICATE_OBSERVATION, UNKNOWN_*, INVALID_BOOLEAN, INVALID_VALUE, MISSING_VALUE, OUT_OF_RANGE, OUT_OF_WINDOW, VIRTUAL_MISMATCH, INSUFFICIENT_SAMPLE, PRD_CRITERIA_DIFFER(정보: 현재 PRD 기준이 동결 기준과 다름 — 판정에는 동결 기준만 사용) 등 |
| `proposal` | PERSEVERE / PIVOT(`pivot_id`) / HOLD(재실험·보류) / SIMULATED. KILL은 자동 제안하지 않음 |
| `simulated` | 가상 자료 별도 집계(실제 결정 근거 아님) |
| `decision_final` | 항상 false |

연속 Pivot 트리거는 `--prior`로 준 이전 분석을 검증한 뒤 직전 cycle부터 끊김 없이 셉니다. cycle 디렉터리 이름은 `cycle-N`이어야 합니다.
- 통과 조건: canonical JSON, 그 cycle 디렉터리의 lock·원자료 해시가 분석 기록과 같음, 같은 lock·자료로 다시 계산한 결과와 같음, VALID, 지표 정의 해시 같음.
- 거부(`PRIOR_REJECTED`, 연속 집계에서 제외): 같은 파일 중복, 같은 동결 실험 중복, 현재 cycle 자기 참조, cycle 번호 불명, N-1부터 이어지지 않음.
- 증거가 부족하면 연속 조건을 충족한 것으로 보지 않습니다.

## 5. decision.json

사람이 결정한 내용을 그대로 적습니다. 필수: `cycle_id(디렉터리 이름), experiment_id, plan_lock_sha256, analysis_sha256, qualitative_review_ref, qualitative_review_status(VALID/NARROWED/HOLD/INVALID), proposal(analysis와 같게), approved_decision(PERSEVERE/PIVOT/KILL/HOLD/RERUN), rationale, approved_by_role, approval_ref, approved_at(실제 날짜), changed_sections[], limitations[], evidence_based_validation(true/false)`.
`qualitative_review_status`는 07 §8 필수 필드 외에 V1 구현이 추가로 요구하는 필드입니다.

근거 참조 형식(`approval_ref`, `qualitative_review_ref`, plan `approval.approval_ref`):

| 형식 | 확인 방법 |
|---|---|
| `file:<저장소 루트 기준 상대 경로>` | 파일 존재를 기계 확인. 정성 검토 파일에 `- 상태: …` 줄이 있으면 `qualitative_review_status`와 같아야 함 |
| `url:https://…`, `issue:<owner/repo>#<번호>` | 외부 근거. 형식만 확인하고 `CHECK [EXTERNAL_REF]`로 사람 확인 대상 표시 |
| 그 밖의 자유 문자열 | 거부(`REF_INVALID`) |

확정 차단(exit 1) 추가 조건:
- 분석 후 원자료가 바뀜(`INPUT_CHANGED`), 같은 lock·자료로 다시 계산한 결과가 다름(`ANALYSIS_STALE`)
- `evidence_based_validation: true`인데 정성 검토가 HOLD/INVALID이고 결정이 HOLD/RERUN이 아님(`QUALITATIVE_NOT_VALID`)
- `evidence_based_validation: true`인데 동결된 protocol.md가 없거나 바뀜(`NO_PROTOCOL`), 사전 승인 근거 파일이 없음

- `evidence_based_validation: true`(실험 근거 결정)는 analysis가 VALID이고 결정이 제안·HOLD·RERUN일 때만 확정됩니다. 승인을 받아도 무효 실험은 유효해지지 않습니다.
- 실험 근거와 다른 사업 판단은 `false`로 적고 11 로그에 "전략 판단 — 실험 근거 아님"을 따로 남깁니다. 이 경우 가설 상태를 검증·기각으로 바꾸지 않습니다.

## 6. HOLD 기록 후보 (V1.1)

기존 분석의 HOLD를 재확인한 뒤 11의 요약 표에 행을 추가하고 새 Cycle 블록을 생성한다. 실험 유효성 판정은 기존 분석기 결과를 따른다. 후보는 별도 폴더에서 검증하고 사용자 승인 후 게시한다.

입력 JSON 필드는 `recorded_on`(실제 기록일), `hypothesis_id`, `experiment_label`(예: E1-r2), `build`, `descriptive_measure`, `learn`, `follow_up`(각각 한 줄), `evidence_files`(cycle 디렉터리 기준 실제 조사 근거 파일 목록)이다. 선택 필드 `strategy`에는 `decision`, `approved_by_role`, `approved_on`, `approval_file`(cycle 기준 경로), `rationale`을 함께 제공한다. 승인 근거의 내용과 실제 조사 여부는 게시 전에 사람이 확인한다. 기존 승인 사실을 인용하거나 전략 판단을 생략한다.

```bash
python3 .claude/skills/lean-prd/scripts/draft_hold_record.py experiments/cycle-N --prd docs/prd --record /path/to/hold-record.json --out /path/to/candidate/11-bml-log.md
```

후보에서 바뀌는 부분은 11의 요약 행과 새 Cycle 블록이다. 수치에는 기술통계 표시가 붙고 정식 판정은 HOLD로 유지된다. 이 경로에서는 자동 통과, 가설 검증 및 MS Go가 차단된다. 기존 판정 승인 흐름에는 계속 `check_decision.py`를 적용한다.

## 7. 제품 전략 결정 기록 (V1.2)

SKILL.md cycle B 6단계의 다섯 요건을 갖춘 HOLD 사이클에만 쓴다. 전용 스크립트는 없다. 후보본을 직접 고친 뒤 `validate_prd.py <후보> --base docs/prd`로 이력 보존(C09)과 문서 간 일치(C05·C07)를 확인하고, 변경 보호 절차로 게시한다. `check_decision.py`는 정식 실험 근거 결정용이므로 이 경로의 통과 증거로 쓰지 않는다.

| 파일 | 갱신하는 것 | 하지 않는 것 |
|---|---|---|
| 01 | 해당 H#의 근거, 불확실성 점수와 이유, 다음 검증 우선순위 | 상태를 `[검증됨]`·`[기각]`으로 변경 (Persevere는 `[활성]` 유지, Pivot·Kill은 `[보류]`, 새 가설은 새 ID) |
| 03 (+04 Must/Won't) | 자료가 뒷받침하는 유지·제외 기능과 그 근거 | 근거 없는 기능 추가 |
| 06 | 해당 E# 상태, 다음 E#의 계획과 시작 조건 | 05·06 경계 변경, 실행한 것처럼 기록 |
| 09 | 해당 MS "조건부 진행", 다음 MS의 시작 조건과 중단 조건 | 정식 "Go" 표시 |
| 10 | Pivot이면 사용한 P# | 트리거 연속 횟수 가산 |
| 00 | 위 변경의 요약 | 새 정보 추가 |

11에는 요약 표에 행을 하나 추가하고(사이클 칸은 `N (전략)`), 기존 HOLD 블록을 그대로 둔 채 새 블록을 덧붙인다.

```
## Cycle N 제품 전략 결정 — YYYY-MM-DD — 대상 가설: H#
- 가설(그대로 인용):
- Build: 무엇을 / 얼마나 걸렸나 / 링크
- Measure: 지표(M#) / 참여자 N명 · 관찰 N건 / 결과값 / 정성 3줄 / 실제 자료 여부 / 정식 유효성(HOLD와 사유)
- 사전 임계값: 통과 / 실패 (06 인용, 커밋 SHA, 자료보다 먼저였는지)
- Learn: 임계값 대비 위치, 예상과 다른 점, 반례, 한계, 계획과 달랐던 점
- 결정: 조건부 Persevere / Pivot(유형, P#) / Kill — 근거 1문장 (승인: 역할·날짜·파일, 정식 검증 아님)
- 변경된 섹션:
```
