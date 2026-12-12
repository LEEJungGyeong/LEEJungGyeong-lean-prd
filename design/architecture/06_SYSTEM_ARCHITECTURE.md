# 06. 시스템 아키텍처

상태: 설계 v0.1. 평가 v0.2 §01~04 계약을 적용. 교수자 필수 경로와 헤딩을 그대로 유지한다. `reference-example/`은 구현 원본으로 사용하지 않는다.

## 1. 목표 및 비목표

- 목표: 한 줄 아이디어 → BML 계획 → 필수 PRD 12개 → 실제 실험 결과 입력 → 결정 제안/사람 승인 → 관련 PRD 갱신.
- V2 핵심: 반복되는 판단 기준을 구조화하고 생성·분석·검증이 동일한 원본을 사용; 의미 검토와 결정론 검사 분리; 실패에 대한 회귀 시험.
- 비목표: 제품 앱 재구현, 별도 서버/DB/웹 대시보드, 범용 다중 에이전트 프레임워크, 별도 유료 모델 API 도입, 자동 사업 결정. AI 평가를 완전히 결정론화할 수 있다고 주장하지 않는다.
- 환경: Claude Code 로컬 프로젝트, Python 3.12 표준 라이브러리(`json`, `csv`, `decimal`, `hashlib`, `pathlib`, `unittest`, `tempfile`, `subprocess` 등), Git/GitHub Actions. Markdown은 원본 규격. 별도 의존성 추가는 필요성과 비용을 기록하고 사람 승인 후.

## 2. 저장소 구조(목표)

```text
repo/
├── .claude/
│   ├── skills/lean-prd/
│   │   ├── SKILL.md
│   │   ├── references/               # 교수자 4개 + 자체 보강/실행 계약
│   │   ├── assets/prd-templates/      # 원본 12개 필수 규격 유지
│   │   └── scripts/
│   │       ├── validate_prd.py        # 교수자 기본 검증 유지·확장
│   │       ├── validate_model.py      # V2 모델 구조/연결/범위
│   │       ├── sync_prd.py            # V2 통제 구역 렌더/드리프트 검사
│   │       ├── freeze_experiment.py   # 사전 기준 동결
│   │       ├── analyze_cycle.py       # 입력 검증·지표 계산·결정 후보
│   │       ├── verify_review.py       # 리뷰 증거 및 점수 계약 검사
│   │       └── check_history.py       # 변경 보호/스냅샷 확인
│   └── agents/prd-reviewer.md         # V2 읽기 전용 역할 지침
├── design/
│   ├── evaluation/                    # v0.2 6개 원본
│   ├── architecture/                  # 본 설계 문서
│   └── decisions/                     # 중요한 변경 근거
├── docs/
│   ├── prd/                          # 공식 12개 + VALIDATION.txt 및 기존 README
│   ├── model/prd-model.json           # V2 활성 계획 원본
│   ├── skill-session.md               # 실제 호출 요약, 모델/환경/제약
│   └── reviews/                       # 실제 리뷰/게이트/사용자 승인 기록
├── experiments/
│   └── cycle-1/
│       ├── protocol.md               # 사람이 읽을 사전 실험계획
│       ├── plan.lock.json             # 동결된 판정 데이터
│       ├── plan.lock.sha256           # 무결성 확인값
│       ├── participants.csv           # 익명화된 적격 참여자 자료
│       ├── observations.csv           # 익명화된 지표 관찰값
│       ├── qualitative.md             # 비식별 정성 응답과 반례
│       ├── analysis.json              # 실제 분석 출력
│       ├── decision.json              # 실제 사람 결정(승인 후만)
│       └── README.md                  # 자료 출처, 제외 내역, 실행 재현 방법
├── evals/
│   ├── cases/                         # S/R/D 입력 및 예상 판정(평가 전용)
│   └── results/                       # 격리된 V1/V2 run 결과·manifest·diff
├── tests/                             # 단위/통합/오류 주입·회귀 시험
├── .github/workflows/                 # 원본 validate-prd.yml 강화, tests.yml 가능
├── .gitignore
├── README.md
└── RETROSPECTIVE.md
```

로컬 작업 경로 `.lean-prd/work/<run_id>/`는 gitignore. 실패/최초 출력/검증 기록은 개인정보 확인 후 `evals/results/` 또는 `docs/reviews/`에 필요한 범위만 보존한다. 실제 사용자 원본 중 식별 가능 자료는 저장소 밖의 로컬 경로에 보관하고 공개 저장소에는 익명화 자료만 둔다. 비밀키·실제 개인 연락처·원본 설문 전체를 무조건 커밋하지 않는다.

## 3. 구성 요소와 권한

| 구성 | 입력 | 책임/출력 | 금지 |
|---|---|---|---|
| Skill (생성 담당) | 원래 아이디어, 제약, 참고 자료, 평가 계약 | 필요한 참조 로드, 생성 순서, 모델/MD 초안, 수정안, 검사 실행 | 실측/사람 검토 발명, 다른 프로젝트 코드 수정 |
| Python validator | 파일/모델/스냅샷 | 객관 오류 ID 및 위치, exit status | 사업 타당성/출처 진위 단정 |
| sync renderer | 모델 + 기존 MD 통제 구역 | 반복값 결정론적 렌더 및 검사 | 자유 서술·사람 메모 덮어쓰기 |
| cycle analyzer | 동결된 계획 + 비식별 관찰 | 유효성, 계산, 지표 상태, 후보 판정 | 자체 임계값/적격 조건 추가, 승인 생성 |
| 독립 reviewer | 읽기 전용 입력/PRD/모델/검증 로그/평가 v0.2 | Q/HF 결과 및 근거, 반례, 수정 요청 | 직접 파일 수정, 생성자 평가를 답으로 사용 |
| 사람 | 평가 결과, 실험 자료, 수정 diff | 출처/가정/제약 확인, 승인, 실제 검토 기록 | 무효 측정을 유효한 제품 검증으로 승격 |
| CI | 커밋/PR | 실제 Python 회귀·검증 결과와 로그 | `|| true` 등 실패 숨김, 비밀 자료 업로드 |

리뷰어는 별도 Claude Code 컨텍스트의 읽기 전용 역할 지침을 우선 사용한다. 설치된 환경이 실제 subagent 및 읽기 전용 실행을 지원하는지 확인한 뒤 구현한다. 지원하지 않으면 별도 세션에 동일 평가 입력만 전달하고 결과를 수동 저장한다. 같은 컨텍스트 자기 검토는 독립 평가로 표시하지 않는다. 코드에 의한 파일 수정 금지는 작업 권한 및 diff 검사로 보강하며 프롬프트만으로 보안 경계가 보장된다고 주장하지 않는다.

## 4. 두 버전의 공정한 경계

| 기능 | V1 (충실한 기준선) | V2 (근거에 따른 개선) |
|---|---|---|
| 생성 | 교수자 스켈레톤 완성, 12개, 가설→지표→MVP 순서, 자체 질문·가정 | 동일 요구 + G0~G3 관문·공통 모델 |
| 원본 | 작성된 MD가 활성 계획 원본, E별 실행 설정을 MD와 대조해 동결 | 공통 모델의 구조화 필드가 권위 원본, MD는 그 값의 표현 |
| 검증 | 기본 11 규칙 + 자체 규칙(최소 2), 의미 자기 검토 및 외부 공통 평가 | 동일 규칙 유지 + 모델/렌더/이력 검증, 독립 리뷰 및 수정 루프 |
| Cycle | 사전 동결한 실험 설정을 읽는 계산/승인 및 갱신, 가상/표본 부족 차단 | 설정을 공통 모델에서 추출, gate 및 감사 로그 강화 |
| 시험 | 공통 P0 테스트; 미지원/실패 그대로 기록 | 같은 P0, P1 구조 강화, 기존 성공 퇴행 방지 |
| CI | 원본 workflow 실패 전파 수정 + 자동 테스트 | 모델/동기화/보호 이력 테스트까지 실행 |

V1에서도 평가 v0.2의 외부 공통 평가를 실행한다. V1이 만족 가능한 요구를 일부러 빼서 점수를 낮추지 않는다. V1에 없는 모델 의존 기능은 명세 04의 P1로 별도 비교한다. V1 구현 결과에서 실제 확인된 문제를 근거로 V2 범위/우선순위를 결정한다. 계획된 기능을 추가해도 실제 효과가 없으면 회고에 그대로 보고한다.

## 5. 파일 간 의존 관계

- 교수자 원본 + design/evaluation → SKILL·references·reviewer·tests의 요구 기준.
- 원래 입력과 확인된 제약 → 문제/고객/H → M·측정 규약 → MVP/요구사항 → E·실험 계약 → 팀·스택 → MS → P/T/Kill → 11 Cycle 0 → 00 요약.
- V2 모델 → 통제 구역 렌더 → MD; 모델 → 실험 스냅샷 → 분석(과거 실험은 최신 모델을 읽지 않음).
- MD + 모델 + 검증 로그 → 외부 평가 → 실패 원인/수정 범위 → 해당 단계. 승인 전은 후보 작업본.
- 실험 원자료 → 분석 → 독립 정성 해석/사람 승인 → 11 및 관련 문서 갱신 → 전체 재검증. 이전 스냅샷 보존.

## 6. 구현할 CLI 계약

모든 명령은 repo root에서 실행 가능해야 하고 경로를 인자로 받는다. 아래 이름은 구현 예정이며 실제 실행 결과가 아니다. 스크립트 경로 공통 접두사는 `.claude/skills/lean-prd/scripts/`.

| 스크립트/인자 | 결과 | 적용 |
|---|---|---|
| `validate_prd.py <prd_dir>` | 원본 형식의 stdout, exit 0/1/2; 선택적 `--report <json>` | V1/V2 |
| `validate_model.py <model> --phase <G1/G2/G3/G4> --report <json>` | 현재 단계 구조 검사, 미래 필드 PENDING | V2 |
| `sync_prd.py <model> <prd_dir> --check` 또는 `--write` | 통제 구역 일치 검증 또는 후보 경로에만 생성 | V2 |
| `freeze_experiment.py --source <approved_contract> --experiment E1 --out <cycle_dir>` | plan.lock.json/hash, 기존 lock 덮어쓰기 거부 | V1/V2 |
| `analyze_cycle.py <cycle_dir> --out <analysis.json>` | 구조화된 계산·유효성·후보 상태 | V1/V2 |
| `verify_review.py <report> --root <snapshot>` | 보고서 schema, 파일 근거, 점수/상태 재계산 | V2 및 공통 외부 평가 도구 |
| `check_history.py --base <snapshot> --candidate <snapshot>` | 보호 구역 삭제·변조/lock 변경 차단 | V2 (V1 수동 diff 대조) |
| `python3 -m unittest discover -s tests -v` | 정상/실패 fixture 테스트 | V1/V2 |

공통 exit 0=명령이 성공적으로 수행됨, 1=검사 실패/데이터 구조 오류, 2=호출/환경/입력 경로 오류(원본 validator 규격 유지). analyzer에서 정상적으로 산출한 HOLD/SIMULATED는 exit 0일 수 있으며 `analysis.json`의 상태가 제품 결정을 차단한다. 프로세스 실패와 가설 실패는 다른 사건이다. 리포트에는 명령, 실제 exit, 오류 ID, 위치, 기대/관찰값, 입력 hash를 기록한다. 로그는 `VALIDATION.txt`와 별도 JSON에 필요한 범위 저장한다.
