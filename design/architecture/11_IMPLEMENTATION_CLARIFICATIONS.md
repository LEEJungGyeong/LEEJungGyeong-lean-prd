# 11. 아키텍처 최종 정적 검토 및 구현 보완 계약 (v0.2)

2026-12-12. 06~10 v0.1을 실제 평가 v0.2 및 학생용 스타터 킷과 대조한 보완 문서. 이 문서는 해당 구현 세부 사항에 한해 06~10보다 우선한다. 평가 01~05의 점수·필수 조건·시험 기대값은 변경하지 않는다. 아래는 구현 계약이며 시험을 통과했다는 보고가 아니다.

## 1. 발견 사항과 구현 수정

| ID | 문제 및 원문 위치 | 해결 계약 | 확인할 시험 |
|---|---|---|---|
| AR01 | 06 §6의 CLI phase는 G1/G2/G3/G4인데 08 §2는 G3a/G3b 분리 | validate_model phase를 G1,G2,G3a,G3b,G4로 명시. 기존 G3 인자는 G3b 별칭. G1에는 segments/H, G2에는 M, G3a에는 F/event/E, G3b에는 roles/tasks/MS/P/T/K, G4에는 전체 모델·참조 완결 검사. 미래 객체 참조는 현재 필드 형식만 검사하고 정의 검사 PENDING. G4에서 미정의는 FAIL | 부분 모델 정상, 현재 필드 누락 실패, 최종 고아 참조 실패 |
| AR02 | 07 §1 product_version과 §2 product.version의 이름 차이 | 제품 버전의 실제 키는 product.version 하나. product_version은 그 의미를 설명하는 용어이며 별도 중복 키를 만들지 않는다. schema_version, plan_revision과 분리 | round trip 및 메타 drift |
| AR03 | 07 §4~5 비율 결과 valid_range 0~100 예시와 §8의 이진 관찰 0/1이 섞임; §2 metrics 필드에 weighting 빠짐 | valid_range는 집계 결과 범위, observation_range는 원관찰 범위. proportion 관찰은 문자열 0/1만 허용하고 집계는 percent 또는 ratio. mean은 observation_range와 결과 범위 별도 명시, weighting 필수(per_observation/per_participant). count는 count_key(participant 또는 observation) 및 unit=count; 관찰에 성공 여부를 섞어 임의 필터하지 않는다. 실제 계산 알고리즘과 사람이 읽는 numerator/denominator/value_rule 일치 확인 | D07,D17,D18,D19, 개인 가중치가 달라지는 정상 사례 |
| AR04 | 07 §7~8에는 window_days/observed_at이 있으나 시작 기준이 없음 | lock에 observation_window{start_at,end_at}, timezone 포함 ISO8601 저장. start 포함/end 제외; start<end 및 window_days와 계획의 관계 기록. 시각 비교는 동일 기준으로 변환. 실제 수집 시작 전에 동결. 지나간 시간은 임의로 조정하지 않으며 새 실험은 새 lock. 기간 밖 자료는 사전 정의된 제외 규칙이 없다면 HOLD | 경계 시각/시간대/기간 밖 자료 시험 |
| AR05 | 07 §4 any/all의 전체 유효성 원칙은 있지만 결합 대상 지정이 불완전 | E.metric_ids 중 mode=decision인 비어 있지 않은 집합을 결정 지표 집합으로 정의. observe_only는 기록만. all/any의 primary/guardrail 목록은 빈 배열, primary_guardrails는 primary 1개와 1개 이상 guardrail, 서로 중복 없이 결정 지표 집합을 정확히 구성. 미정의/중복/누락은 실패. 결정용 지표 하나라도 INVALID면 결합 전에 HOLD | D20 및 누락/observe_only 참조/중복 시험 |
| AR06 | 07 §2~4의 eligible 값만 신뢰하면 세그먼트/동의/표본 기준 우회 가능 | lock에 적격 판정에 필요한 필드·허용값·사전 확인 절차를 명시. 참가자의 segment/eligible/consent/completed 및 자료 일치 확인. 참여자 키는 중복 금지, 지표별 고유 유효 참여자 수는 max(5, 계획 최소) 이상(실제 Cycle 1). 가상은 분리. 단순 CSV 플래그만으로 동의/사실 진위를 증명하지 못하므로 사람 확인 필수 | D08,D09,D14~D17,D24 |
| AR07 | 07 §6 마커 누락 시 자동 삽입 금지인데 최초 V2 MD에는 원래 마커가 없음 | 초기화는 원본 템플릿의 필수 헤딩/표 열을 그대로 둔 별도 후보에서만 수행. 신규 V2 생성 및 V1→V2 이관은 매핑 목록과 diff 확인 후 1회 초기화. 일반 --write는 마커가 없거나 중복이면 오류. 11의 기존 로그/사람 메모는 렌더 범위 밖, 00 메타/요약은 영향 여부 검토. 원본 validator가 렌더된 표를 정상 읽는지 확인 | 마커 없음/중복/정상 초기화, 자유 서술 보존, D22 |
| AR08 | 06/08의 후보 경로와 기존 PRD를 사용해야 하는 명령이 섞일 수 있음 | 모든 생성·평가·검증에 대상 경로 명시. candidate root를 run manifest에 기록. 생성 중 docs/prd 실제본을 검사하거나 변경하지 않는다. 게시 전 후보 검증·diff·기준 commit 및 사용자 파일 변경 검사. 정상/실패 fixture 역시 별도 임시 디렉터리. 승인 없는 원본 변경 금지 | S04, 잘못된 경로 거부, 기존본 해시 유지 |
| AR09 | 07 §9 review.json의 quote_or_observation 혼합으로 기계적 근거 검증이 모호 | evidence 항목에 kind=file_quote/structured_observation/external_reference 명시. file_quote는 실제 상대 경로와 정확한 문자열, structured_observation은 파일+검증 결과 또는 JSON pointer, external_reference는 확인 기록 참조. 실제 파일/관찰 대조 실패는 해당 검사 UNKNOWN 또는 FAIL, 의미와 외부 진위는 사람 검토. report schema의 Q/HF ID 전수·중복·상태·score 재계산. 중간 phase PENDING 허용, G4 모든 Q 확정 평가(UNKNOWN은 점수 0) | R08c/d, 허위 인용·경로 탐색·중복 ID·점수 조작 |
| AR10 | 08 §6 상태 하나로 공식 제출 가능성과 자체 목표를 혼동할 수 있음 | official_submission_status, internal_quality_status, product_experiment_status 별도. SUBMISSION_READY는 공식 제출물과 내부 정책 모두 충족한 상태. 공식 제출만 가능한 경우 상태를 별도로 보고하고 성공으로 포장 금지. 가상 실험/유효 HOLD도 정직한 기록 가능 | R08b, G7 체크 |
| AR11 | 09 I2/I3·04 §8에서 P0의 의미 평가/외부 평가와 내부 리뷰, V1/V2 자동 수정 비용이 혼동될 수 있음 | 외부 평가 세션은 원래 입력·스냅샷·동일 rubric을 받으며 결과를 생성기에 자동 반환하지 않는다. 내부 수정 루프만 비교 대상 기능. 최초 산출물/최종 산출물 별도 보존. 양 버전 2회 제한은 전체 호출당, 사용자 승인 후 새 실행은 별도 run. S01~03 입력/응답 및 외부 평가 계약은 실행 전에 고정 | V1/V2 동일 평가·수정 한도, 원본 결과 보존 |
| AR12 | 09 §4의 테스트/실제 PRD 검증은 미생성 시 무엇을 실패로 볼지 구분 필요 | CI job을 fixture 테스트와 제출 PRD 검증으로 분리. 초기 개발에서 PRD가 아직 없으면 명시적인 NOT_READY 상태 및 해당 job 실행/skip 근거 기록, 제출 브랜치/태그의 PRD 누락은 실패. 실제 validator exit code 보존(pipefail), 실패 artifact 항상 보존. D25는 격리 branch/PR에서 실제 확인; 원본 workflow 변경 전 baseline 보존 | D25, PRD 부재/정상/실패 실제 CI 결과 |

## 2. 구현 중 추가로 확정해야 하는 기술 항목

- 모든 스크립트에 동일 JSON 로더·정확한 Decimal 파서·ID 참조 규칙을 가능한 공유한다. 수치 입력에서 bool/NaN/Infinity 거부. 단순 계산식 문자열을 eval/exec하지 않는다. 실제 사용하는 지표의 계산 방식을 지원하거나 검토된 수동 재현으로 명시한다.
- `mvp_available_hours`는 사용자 제약에서 산정한 1인 2주 실제 가용 시간. 사람/역할이 여러 개라도 동일인의 시간을 중복 계산하지 않게 role에 담당자 식별용 비개인 ID와 배분 상태를 기록한다. 실제 인력과 계획 인력을 분리하고, 확보되지 않은 인력을 필수 전제로 삼으면 조건부 계획으로 표시한다. 기간·예산 단위와 구축 작업/실험 운영 작업의 범위를 명시한다.
- V2 model과 schema는 기계 판독 가능한 형태로 구현하되 별도 라이브러리 불필요. 표준 라이브러리 타입/조건부 검증을 우선. 모든 자유 서술을 모델화하지 않는다. 비교 단계에서 스키마 변경은 revision 및 fixture 기록과 함께 한다.
- 실제 Claude Code의 로컬 스킬 호출/서브에이전트 지원 및 읽기 권한은 설치 환경에서 검증한다. 지원하지 않으면 별도 세션 수동 리뷰로 대체하고 한계 기록. 평가 규격에서 독립 평가로 주장할 수 없는 자기검토와 구분한다.
- 공통 모델·lock·리뷰·manifest의 생성 시점, 해시 대상 바이트 및 경로, 이력 보존/정정 규약을 구현 전에 작은 정상 fixture로 고정한다. 해시는 수정 탐지이지 실제 사용자/승인/작성 시점 증명은 아니다.

## 3. 변경 범위와 미검증 사항

공식 평가 v0.2 원문, 아키텍처 06~10, 교수자 제공 파일을 보존하고 보완 규칙만 추가한다. 실제 구현, CLI, JSON Schema, Claude Code 자동 인식/권한, Actions, 성능, DemandLab 실제 실험은 전부 미실행 상태다. 공식 원본 간 상충사항은 평가 01 SRC-01~06을 따르며 확인이 필요하다. 이 보완 문서도 실제 시험에서 오류가 발견되면 변경 근거와 영향을 기록한다.
