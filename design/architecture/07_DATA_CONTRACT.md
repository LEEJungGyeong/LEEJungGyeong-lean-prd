# 07. 공통 데이터 및 인터페이스 계약

상태: 설계안. v0.2의 Q04/Q06/Q08, HF01~06/HF08/HF10을 구현 가능한 계약으로 구체화한다. 아래 예시는 합성 데이터이며 DemandLab의 확정 가설·수치가 아니다. 구현 시 실제 JSON 구조 검증 및 테스트가 필요하다.

## 1. 원본 권한과 버전

V1: MD는 현재 기획 원본. 실행할 E의 동결 설정을 별도로 작성하고 05·06·09·10과 값/단위/대상/표본/결합을 대조한다. 분석기는 동결 설정만 읽는다. V2: `docs/model/prd-model.json`은 ID·연결·수치·판정 기준의 현재 원본이다. MD 통제 구역은 렌더된 표현, 자유 서술은 사람/AI가 작성하는 문서 원본이다. 양방향 자동 편집을 하지 않는다. 충돌 시 모델과 실제 사용자 의도를 확인하고 승인된 방향으로 재동기화한다. 문서에서 값을 고쳤다는 이유로 모델이 조용히 변경되지 않는다.

- `schema_version`은 데이터 계약 버전; `plan_revision`은 계획 개정 번호(정수, 초기 1, 승인한 변경마다 +1); `product_version`은 PRD 표시 버전 문자열. 버전 의미를 혼동하지 않는다.
- 모델은 UTF-8 JSON, 키 중복 거부, NaN/Infinity 금지, 필수 값 누락/잘못된 타입/알 수 없는 enum은 오류. 배열의 ID 유일성 검사. 키 이름과 ID는 명시적 참조. JSON에 존재한다고 사실 확인된 것으로 취급하지 않는다.
- 수치 비교는 Python Decimal. 소수는 JSON 문자열(예 `"70"`, `"0.35"`)로 저장, 단위 별도. 인원·기간·위험 점수는 정수. 불리언은 수치로 받지 않는다. %는 0~100, ratio는 0~1; 암묵 변환 금지. 금액은 통화와 기간, 시간은 단위 명시. 분석에서는 가능한 경우 정수 비율의 교차 곱으로 경계 비교, 표시는 별도 반올림. 계획/결과 수치의 단위를 혼용하지 않는다.
- 새 H/M/E/P/T는 기존 ID를 재사용하지 않고 추가. 기각된 ID는 retired/rejected로 보존한다. 활성 객체에 기각 ID를 연결하지 않되 과거 기록의 참조는 허용한다. MS0~MS3는 현재 계획에서 고정 ID를 유지한다.

## 2. 모델 필드 표

모든 배열은 G4에서 필수. 중간 gate에서는 08 문서의 단계별 생성 범위만 강제한다. `evidence_refs`는 §3 참조. 자유 서술은 필요할 때 짧은 설명만 저장하고 PRD 전문은 넣지 않는다.

| 객체 | 필수 필드 및 형식 | 연결/불변 조건 |
|---|---|---|
| root | schema_version, plan_revision, product{name,version,updated_on}, constraints, evidence, segments, hypotheses, metrics, features, events, experiments, roles, tasks, milestones, pivots, triggers, kill_rules | G4 전체 검사, 날짜 YYYY-MM-DD |
| constraints | weekly_hours_per_person, budget_monthly{amount,currency}, mvp_max_days(≤14), mvp_available_hours, platform_constraints[], other_constraints[], evidence_refs[] | 명시 입력 우선; 기본 가정 표시. 주당 시간×2 이내로 산정; 팀이 늘어도 1인 기준 상한 충족 |
| segments | id(C1…), label, eligibility_description, eligibility_fields[], evidence_refs[] | 실험 적격성은 구조화 입력과 사전 확인 근거를 함께 사용; 라벨 문자열 추측 금지 |
| hypotheses | id(H#), type(value/growth), status(active/validated/rejected/retired), statement, segment_id, uncertainty(1~5), impact(1~5), risk_rationale, metric_ids[], evidence_refs[] | 곱은 계산; 활성 H→결정용 M/E/MS 존재; 동률 정책 02 §3 |
| metrics | id(M#), name, aarrr_stage, mode(decision/observe_only), hypothesis_ids[], definition, unit, observation_unit, aggregation, valid_range, numerator_rule/denominator_rule 또는 value_rule, missing_policy, duplicate_policy, pass, fail, target_reason, baseline, evidence_refs[] | decision에 기준·H 필수; observe_only는 pass/fail null 허용 및 결정/트리거 참조 금지. 기본은 높은 값이 좋음, 낮은 값의 계약은 §4 |
| features | id(F#), name, scope(in/out), priority(Must/Should/Could/Wont), hypothesis_ids[], experiment_ids[], rationale, revisit_condition | in=Must 및 H/E 연결(측정·안전 장치도 지원 H 연결); out≠Must. 실제 04와 대조 |
| events | name(snake_case), metric_ids[], trigger, properties[], collection_owner | 04/05 동일 이름·속성; 원문/개인정보 최소화 |
| experiments | id(E#), hypothesis_ids[], metric_ids[], milestone_id, target_segment_ids[], min_participants, min_observations_by_metric, window_days, procedure, eligibility, combination, invalid_policy, grey_policy, fail_policy, build_ref, data_schema_version, status | 최고 위험 H의 E 우선. decision M만 판정 결합; 표본/기간/관찰 규약 명시 |
| roles | id(ROLE#), title, skills[], staffing_status, weekly_available_hours, milestone_ids[] | FTE 표시 필요 시 주40시간 기준 가정 명시; 실제 확보/예정 구분 |
| tasks | id(W#), title, feature_id 또는 experiment_id, role_id, milestone_id, estimate_hours, dependency_ids[] | 순환 의존 금지, 동일 작업 중복 계산 금지, 담당/기간 일치 |
| milestones | id(MS0…MS3), title, start_week,end_week, hypothesis_ids[], experiment_ids[], deliverables[], go_conditions[{metric_id,condition:pass}], no_go_trigger_ids[], role_ids[] | MS0 최고 위험; 기본 각 2주, 압축 이유 기록; 조건은 지표 ID 참조, 숫자 재기입 없음 |
| pivots | id(P#), type, change, keep, drop, expected_cost, status | 실제 유지/변경 내용 필요 |
| triggers | id(T#), metric_id, condition(fail/grey), consecutive_cycles, pivot_id, comparability_rule | 동결된 metric 기준에서 도출; 비교 가능한 유효 사이클만 연속 집계 |
| kill_rules | id(K#), description, structured_condition(지원되는 경우), manual_review_required=true | 미지원 복합 규칙은 자동 Kill 금지, 증거 검토 및 사람 결정 |

ID 패턴 H/M/E/MS/P/T는 교수자 원본을 따른다. C/F/ROLE/W/K는 보조 ID이며 교수자 필수 표의 열을 바꾸지 않는다. 역할 가용 시간 검사는 각 마일스톤의 실제 주 수×역할의 가용 시간과 그 구간 작업 합을 비교한다. MVP 구축 작업 전체 합은 1인 기준 가용 시간에도 맞아야 한다. 실제 의존 일정 가능성과 합리적 추정은 AI/사람 검토가 필요하다.

## 3. 근거 계약

`evidence` 항목: `id`(EV#), `kind`(ASSUMPTION, USER_PROVIDED, FILE_CONFIRMED, EXTERNAL_CONFIRMED, MEASURED, UNVERIFIED), `claim`, `source`(상대 경로/URL/세션 식별자), `locator`(헤딩/라인/표 ID), `checked_on`(확인일 또는 null), `note`. MEASURED에는 해당 cycle ID와 비식별 근거 파일이 필수. 가정은 이유를 명시하고 실측으로 승격하지 않는다. 외부 URL을 적는 것만으로 확인 완료가 아니다. PENDING/UNVERIFIED는 실제 근거가 없다는 뜻이지 거짓으로 단정한 것이 아니다.

## 4. 지표 및 판정 엔진의 최소 지원 범위

| aggregation | 요구 자료 | 계산 |
|---|---|---|
| proportion | 각 관찰의 이진 값 0/1, 고유 관찰 키 | 성공 관찰수/유효 관찰수; percent이면 ×100 |
| mean | 숫자 관찰값, 유효 범위, 단위 | 값의 합/유효 관찰수 |
| count | 관찰 또는 participant 단위 명시, 키 | 고유 유효 키 개수 |

관찰 단위 enum: participant, review, item, session 또는 명시적 사용자 정의 키. 동일 참가자 여러 관찰이면 participant 수와 observation 수를 별도 계산. 개인별 비율의 평균이 필요하면 `aggregation=proportion`, `weighting=per_participant`로 각 개인 비율을 먼저 계산하고 동일 가중 평균; `per_observation`이면 전체 관찰 합산. mean에도 weighting을 명시한다. 다른 계산식(중앙값, 생존율, 복잡한 코호트 등)은 계획에서 `manual_verified`로 표시하고 계산식과 원자료를 사람 대조 후 기록; 엔진이 미지원 지표를 임의 계산하거나 자동 결정하지 않는다. 실제 실행할 E는 구현 지원되는 지표 선택 또는 검토된 계산 규약/추가 테스트 확보.

판정 필드 `pass:{op:"gte",value:"70"}`, `fail:{op:"lt",value:"50"}`. 지원 방향 (gte,lt) 또는 (lte,gt), 높은 값 통과 경계>실패 경계, 낮은 값 통과 경계<실패 경계; 같은 경계는 회색이 없는 명시적 설계로만 허용. 범위 외 경계 또는 겹침은 오류. MD 공식 `통과 ≥ | 실패 <` 표 호환을 우선하여 실제 제품 계획은 시간 절감률처럼 의미 보존되는 지표로 정규화하는 것을 기본으로 한다. 원래 낮은 지표가 필요한 경우 판정 방향을 별도 명시하고 원본 헤딩/열/검증기 호환을 사람 확인한다. 엔진의 D19 단위 시험은 방향 처리 기능 자체를 시험한다.

복수 지표 결합 `combination:{kind:"all"|"any"|"primary_guardrails", primary_metric_ids:[], guardrail_metric_ids:[]}`. 모든 결정 지표 데이터 유효성은 사전 조건. all: 하나라도 FAIL→FAIL, 전부 PASS→PASS, 그 외 GREY. any: 하나라도 PASS→PASS, 전부 FAIL→FAIL, 그 외 GREY. primary_guardrails: 주지표 하나와 모든 가드레일이 PASS해야 PASS, 하나라도 FAIL이면 FAIL, 그 외 GREY. 가드레일을 any에서 선택적으로 무시하지 않는다(필요 시 primary_guardrails). 지표 INVALID면 전체 HOLD. 예외는 새 정책과 회귀 테스트를 먼저 추가하지 않는 한 허용하지 않는다.

## 5. 공통 원본의 예시(일부 객체만 발췌)

```json
{
  "schema_version": "1.0",
  "plan_revision": 1,
  "metrics": [{
    "id": "M1", "name": "과제 완료율", "mode": "decision",
    "hypothesis_ids": ["H1"], "unit": "percent", "observation_unit": "participant",
    "aggregation": "proportion", "weighting": "per_observation",
    "valid_range": {"min": "0", "max": "100"},
    "numerator_rule": "value == 1", "denominator_rule": "유효 관찰 전체",
    "missing_policy": "hold", "duplicate_policy": "hold",
    "pass": {"op": "gte", "value": "70"}, "fail": {"op": "lt", "value": "50"}
  }],
  "experiments": [{
    "id": "E1", "hypothesis_ids": ["H1"], "metric_ids": ["M1"],
    "milestone_id": "MS0", "target_segment_ids": ["C1"],
    "min_participants": 5, "min_observations_by_metric": {"M1": 5},
    "window_days": 2, "combination": {"kind": "all", "primary_metric_ids": [], "guardrail_metric_ids": []}
  }],
  "milestones": [{"id": "MS0", "go_conditions": [{"metric_id": "M1", "condition": "pass"}], "no_go_trigger_ids": ["T1"]}],
  "triggers": [{"id": "T1", "metric_id": "M1", "condition": "fail", "consecutive_cycles": 2, "pivot_id": "P1"}]
}
```

위는 관계를 설명하는 발췌이며 완전한 모델 fixture가 아니다. 통과 70%라는 숫자는 metric에 한 번만 정의한다. MS/트리거가 값을 복사하지 않고 M1의 조건을 참조한다. D06/D07/D08/D09는 문서 또는 설정을 고의 변경해 검사한다.

## 6. Markdown 동기화 (V2)

필수 헤딩과 기존 12개 파일명/메타/표 열은 원본 `prd-section-guide.md`, templates, validator를 우선한다. 통제 구역은 해당 헤딩 아래의 전체 표/목록/실험 블록을 `<!-- lean-prd:begin <key> -->` 및 `<!-- lean-prd:end <key> -->`로 둘러싼다. 마커는 정확히 1쌍, 순서 정상, 중첩 금지; 누락 시 자동 삽입하지 않고 오류/초기화 단계 분리. `sync_prd --check`는 동일 모델에서 계산한 표와 실제 영역을 비교한다. `--write`는 후보 디렉터리에서만 해당 영역 교체. 사람 자유 서술과 메모 영역은 그대로. 렌더 순서는 ID의 수치 순, stable formatting, escape pipe/newline. 모델과 MD의 주요 필드 변경을 diff로 확인한다.

| 파일 | 통제 구역 key / 모델 값 |
|---|---|
| 00 | overview-links / 문서 맵(요약 자체는 AI/사람 검토); 메타 |
| 01 | hypotheses / 가설 표와 위험 점수/순위 |
| 02 | segments / 세그먼트 ID·적격 정의 |
| 03 | scope, mvp-targets / In/Out, M 목표와 연결 |
| 04 | priorities, events / MoSCoW Must 및 이벤트 |
| 05 | metrics, events / AARRR 지표 표·정의·기준·이벤트 |
| 06 | experiment-priority, experiment-contracts, thresholds, samples / H/M/E, 대상·표본·기간, 임계값·결합, BML 계획의 통제값 |
| 07 | roles / 역할·가용 시간·담당 MS |
| 08 | 자유 서술 중심(스택·출처·비용은 원본 표 유지; 예산 합계 검토), 메타 |
| 09 | milestones, milestone-gates, work-hours / MS 연결 및 수치 종료/No-Go/담당·작업량 |
| 10 | triggers, pivots, kill-conditions / 연결 옵션 및 규칙 |
| 11 | 새 cycle 블록은 승인된 결과로 한 번 추가, 과거 로그와 사람 메모는 보호 구역; 현재 Cycle 0 포함 |

모든 12개 메타는 모델의 제품/버전 및 관련 H에서 파생하거나 validator로 대조한다. 원본 템플릿 05는 목표 근거 열이 있으므로 유지. 통제 구역 외에 반복 수치가 나타나는 00/03/06/09/10 자유 서술 및 요약도 일치 검사/의미 검토에 포함. 렌더된 블록만 통과했다고 모든 문장 일관성을 보장하지 않는다. 작업량과 비용이 맞는지 별도 검사. Markdown 파싱 범위 밖은 AI/사람 검토.

## 7. 사전 실험 스냅샷

`plan.lock.json` = schema_version, product, plan_revision, source_commit, experiment_id, H/segment/M 정의 전부, E의 eligibility/표본/기간/결합/무효/회색/실패 규칙, 관련 MS/P/T/K 규칙, 비교 가능성 규약, protocol_sha256, approval_ref. 사람이 실제 실험 프로토콜과 기준을 검토한 뒤 동결하고 실험 자료 수집 전에 git commit을 남긴다. 표준 UTF-8 canonical JSON(키 정렬, 고정 구분자, 끝 newline) 바이트의 SHA-256을 저장. 해시와 commit은 수정 탐지/시간 순서의 자료일 뿐 사전 등록/자료 진위 자체의 독립 증명은 아니다. lock, hash, 승인 기록을 함께 수정하는 행위는 이전 commit과 diff로 검사한다. 재실험은 새 cycle 경로/lock; 과거 기준 덮어쓰기 금지. 새 계획의 목표 수정은 새 revision, 이전 비교 결과와는 별개.

## 8. 실험 파일 데이터 계약

`participants.csv`: participant_id, segment_id, is_virtual(0/1), eligible(0/1), eligibility_reason, consent_recorded(0/1), completed(0/1). 실제 동의 및 적격 판단은 익명 기록과 사람이 확인. unknown segment/중복 id/invalid boolean은 오류 또는 HOLD. 전체 참여자와 실제 적격 완료 참여자를 분리 보고. `observations.csv`: participant_id, metric_id, observation_id, value, observed_at(ISO8601), is_virtual(0/1). key=(participant_id,metric_id,observation_id); participant 단위면 1개만 허용. 자료의 이진 값은 0/1만, 수치값은 finite decimal; 단위는 lock에 지정. participant의 virtual과 observation의 virtual 불일치는 무효. 미정의 ID/중복/결측/관찰 기간 이탈은 사전 규약 없으면 HOLD. 가상은 별도 결과로 분리. 제외한 사람/관찰과 이유를 보고. 각 결정 M의 고유 유효 참여자 수와 min_observations를 검사; 전체 최소가 충족되어도 특정 필수 M 미달이면 HOLD. 결측 제외가 사전 허용되어도 유효 N 최소는 유지.

`analysis.json` 필수: schema_version, experiment_id, plan_revision, lock_sha256, input_hashes, validity(VALID/HOLD/SIMULATED/INVALID), counts(total,real,eligible,valid_by_metric,virtual), metrics[{metric_id,value,unit,n_participants,n_observations,status,reason}], combined_status(PASS/FAIL/GREY/INVALID), issues[], proposal(PERSEVERE/PIVOT/KILL/HOLD/SIMULATED), evidence_refs[], decision_final=false. 판정 후보는 사전 P/T/K 및 연속 사이클을 근거로 하며 불충분하면 HOLD. 분석 자체는 정성 의미를 판단하지 않으므로 후속 검토 전 확정하지 않는다.

`decision.json` 필수: cycle_id, experiment_id, plan_lock_sha256, analysis_sha256, qualitative_review_ref, proposal, approved_decision, rationale, approved_by_role, approval_ref, approved_at, changed_sections[], limitations[]. 승인 증빙은 실제 사람이 제공/확정해야 하며 AI가 승인자로 행세하지 않는다. 제품 검증 실패/보류 기록과 별도의 사업적 전략 변경을 분리한다. 파일 경로 공개 전 개인정보 확인.

## 9. 평가 결과 계약

`review.json`: schema_version, run_id, phase(PLAN/EXECUTION), gate, snapshot_hash, rubric_version("0.2"), reviewer{kind,model,session_ref}, timestamp, checks[{id,status,evidence:[{path,heading_or_range,quote_or_observation}],reason,remediation,severity,object_ids[]}], hard_fails[{id,status,blocking,evidence,reason}], automated_checks[{command,exit_code,log_path}], status, score, blockers, revision_count. Q PASS/FAIL/UNKNOWN, 중간 단계 미래 검사는 PENDING; G4는 Q01a~Q09d 전수 검사. HF PASS/FAIL/UNKNOWN/PENDING. 코드가 스냅샷 내 상대 경로/근거 문구·허용 ID·중복·누락을 검사하고 점수를 재계산한다. 코드가 확인할 수 없는 의미/외부 사실은 별도 검토. 경로 탐색(`..`, 절대경로, 외부 symlink) 차단. 외부 근거는 별도 evidence_refs 및 확인 기록. 차단 조건이 남으면 REVIEW_REQUIRED; 목표 점수와 AI 자신의 생성 평가는 근거로 삼지 않는다.
