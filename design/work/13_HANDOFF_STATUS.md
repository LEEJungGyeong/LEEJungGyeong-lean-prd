# 13. 작업 상태 / 인수인계

작성일 2026-12-12. 현재 구현 전 준비 패키지. 이 파일은 진행 중 갱신하거나 실제 기록을 링크한다. 상태는 NOT_STARTED/IN_PROGRESS/PASS/FAIL/BLOCKED; 과제 점수 또는 제품 결과와 별개.

## 최신 제출 준비 상태 — I8 최종 보완 (2026-12-16)

- 제출 브랜치 `i8-submission-v1`, Skill V1.2 `5b9f102`. 아래의 V1.1 이하 절은 당시 이력이다.
- Cycle 1: M1 60%(3/5), 정식 유효성 HOLD, 제품 전략 조건부 Persevere(사용자 승인). MS0 조건부 진행, 다음 검증은 H2. E1-r2와 E2~E5는 NOT_RUN.
- 사용자 승인 계획: 본인 1명, 주 8h(0.20 FTE), 신규 서비스 이용료 월 0원, 로컬 모델 `gemma3:4b`. 과거 실적이 아니다. MS2의 두 번째 채점자는 미확보.
- 사용자 확인 완료(2026-12-16): 공식 가격 페이지 7개, LMS에 이 저장소 URL 제출(2026-12-12 23:59 표시). LMS 정보는 바꾸지 않는다. LMS 상세 공지 원문은 열람하지 못했다.
- 최종 반영: 사용자 승인에 따라 PR로 `main`에 통합하고 `v1.0` 태그로 고정한다. 이후 추가 개발이나 실험은 계획하지 않는다.
- [회고](../../RETROSPECTIVE.md) · [최종 제출 점검](../../review/i8-submission/SUBMISSION-CHECK.md) · [검증 출력](../../docs/prd/VALIDATION.txt)

## 이전 제출 준비 상태 — I8 V1.1

- 제출 브랜치 `i8-submission-v1`, V1 `e8e004c` 기반, HOLD 기록 개선 `531f37a`. V2 `62e2c23` 비교와 원본 이력은 별도 이력에 보존한다.
- 사용자의 실제 V1.1 cycle 재호출 및 게시 승인 완료. Cycle 1 정식 HOLD, H1 활성, MS0 Go 차단. E1-r2는 사용자 결정에 따라 미실행이며 06·09 날짜는 동결 및 계획 이력이다.
- [실제 세션](../../docs/skill-session.md), [회고](../../RETROSPECTIVE.md), [최종 제출 점검](../../review/i8-submission/SUBMISSION-CHECK.md), [최종 PRD 검증 출력](../../docs/prd/VALIDATION.txt).
- 원격 공개와 main 통합, 제출 태그, 교수·조교 접근, LMS 제출은 별도 단계다.

## I8 제출용 worktree — 2026-12-16

- V1 `e8e004c` 기반 `i8-submission-v1`에서 사용자 승인 후 PRD v0.4 12개를 `docs/prd/`에 반영했다. 이전 v0.3은 [별도 보존](../../review/i8-v0.3-baseline/prd/)했고 [반영 diff](../../review/i8-human-review-final/PRD-published.diff)를 남겼다.
- 개인 기획 경험 1인칭 수정, 실제 카페 모집 우선 반영, E3/E4 채점·추적 공수와 관찰 후 일정 보완, 검토 메모 표를 정리했다. 로컬 참조 파일 존재 및 공개 출처 페이지를 확인했다.
- V1 검증기 종료 코드 0, 21 통과·실패 0·경고 0. [실제 출력](../../docs/prd/VALIDATION.txt).
- 실제 인터뷰 7명, 적격 5명, M1 3/5(60%). 정식 cycle은 사전 동결 원본 미확인으로 HOLD 상태다. 이 worktree의 아래 표에는 V1 분기 당시 이력이 포함되어 있다.

## 확정된 설계 입력

- 프로젝트: LeanPRD — Eval-Driven Agent Skill (개인 과제). 적용 제품 후보 DemandLab(공동 DevDay 프로젝트, 개인 과제 기여 분리).
- 교수자 원본: design/official/ 및 루트 스타터 킷. 교수자용 완성 예시 미포함.
- 내부 평가: evaluation v0.2 보존 (2026-12-12 사용자 승인으로 V1 기준 동결, I0-freeze-approval 기록). 아키텍처: 06~10 v0.1 + 11 보완 계약 v0.2. 초기 85점/각3/4/필수13/HF12/수정 2회/41 상위 시험 계획. 41개는 실제 실행 횟수 아님.
- 원본 파일 SHA-256은 design/starter-baseline.sha256.json. 설계 문서 SHA-256은 design/design-baseline.sha256.json. Git 기준선은 로컬 커밋 `d637b69`(원본)·`90f9264`(평가·아키텍처 동결)로 기록됨(I0). 태그는 만들지 않음.
- 원격(과제 저장소): `origin` = https://github.com/LEEJungGyeong/LEEJungGyeong-lean-prd.git (2026-12-12 연결, `ls-remote` exit 0·ref 없음). **push 한 적 없음**, `main` upstream 없음. 원격 공개 여부·교수자 접근 권한 미확인.
- 로컬 커밋(`main`): `d637b69` 원본 기준선 → `e481e7d` I0 기록 → `90f9264` 평가·아키텍처 동결 → `0f57763` I1 → `5f09137` I1.1 → `015c1c2` I2. I2.1 변경(IR01~IR14 수정·회귀 시험·문서·로그·이 파일)은 미커밋.
- DemandLab 참고 저장소: https://github.com/LEEJungGyeong/DemandLab (DevDay 공동 프로젝트, 실제 PRD 생성 대상). 주소만 기록. I3에서 최종 브랜치·커밋 SHA 확인 후 읽기 전용 분석. 수정 금지, 전체 소스 복사 금지.
- 실제 DemandLab 코드 스냅샷/가설/고객/예산/시간/참여자 모집/실험 결과 아직 미확정. 다른 학생의 실험 결과를 사용하지 않는다.

## 분기 당시 진행 상태 (이력)

| 단계 | 상태 | 증빙/남은 일 |
|---|---|---|
| 설계 준비 | PASS(문서 정적 확인 범위) | 원본 22개, 평가/아키텍처 및 보완 문서, 실행 지침; 실제 코드 동작 미검증 |
| I0 로컬 준비 | PASS (2026-12-12) | 로그 `design/work/logs/I0-2026-12-12.md`, 동결 승인 `design/work/logs/I0-freeze-approval-2026-12-12.md`. 원본 22/22·설계 19/19 일치, Python 3.12.7, Claude Code 2.1.345(Desktop 번들, PATH 없음). Git 로컬 `main`, 기준 commit `d637b69`, remote 없음. `lean-prd` 스킬 로드 확인(호출 미실행). 평가 v0.2·아키텍처 11 동결: 사용자 승인. 미확인 유지: GitHub Actions, gh 인증, 서브에이전트 읽기 전용 |
| I1 V1 Skill | I1.1 보완 커밋 `5f09137` (2026-12-12). 사용자 승인으로 I2 진입 | I1 커밋 `0f57763`(로그 `design/work/logs/I1-2026-12-12.md`, 검수용 `I1-review.zip`은 프로젝트 외부). 외부 독립 검수 REV-01~14 → I1.1 로그 `design/work/logs/I1.1-2026-12-12.md`, diff `I1.1-2026-12-12.diff`. SKILL.md 본문 283줄·TODO 0. 정적 검사만, 실제 호출 NOT_RUN(I3) |
| I2 V1 검사 | REVIEW_REQUIRED — I2 커밋 `015c1c2`, 외부 검수 결함 IR01~IR14를 I2.1에서 수정(2026-12-12, 미커밋). I2.1 로그 `design/work/logs/I2.1-2026-12-12.md`: 신규 47건(결함 33·대조군 14) 수정 전 33건 미검출 → 수정 후 전부 일치, 전체 unittest 21개 OK exit 0(`evals/results/I2.1-unittest-2026-12-12.txt`). 이하 I2 원 기록: | 로그 `design/work/logs/I2-2026-12-12.md`, diff `I2-2026-12-12.diff`, 결과 `evals/results/I2-deterministic-2026-12-12.md`. 자체 규칙 C01~C09 + freeze/analyze/check_decision + 합성 fixture. 로컬 unittest 20개 OK(exit 0), 사례 PASS 76·FAIL 0·NOT_RUN 17(S01~08, R01~08, D25b 실제 Actions)·UNSUPPORTED 1(D13). 원본 validator 한계 I2-F01~F03 기록. 실제 Skill 동작·PRD 품질 미검증 |
| I3 V1 실행 | NOT_STARTED | 실제 호출 및 결과 |
| I4 개선 선정 | NOT_STARTED | V1 실측 근거 대기 |
| I5 V2 공통 원본 | NOT_STARTED | 모델/렌더/동결 |
| I6 V2 평가 | NOT_STARTED | 리뷰어·관문·복귀 |
| I7 비교 | NOT_STARTED | 동일 입력/평가/전체 실행 |
| I8 실제 BML | PRD 반영 완료 · 정식 cycle HOLD | I8 제출용 브랜치에서 승인된 v0.4 반영. 아래 I8 기록 참조. |
| I9 제출 | NOT_STARTED | 최신 증빙·회고·Actions·제출 |

## 실제 기록 형식

- 단계 / 날짜 / run_id / 기준 commit / 실제 명령 및 종료코드 / 결과 파일 / 변경 파일 / 실제 사용자 승인 여부 / 남은 문제 / 다음 단계.
- 실제 사용자 검토와 AI 제안을 구분. 실제 측정치/점수/통과 로그는 아직 없다. GitHub 생성/푸시/제출 또한 수행되지 않았다.

## 다음 사용자 행동

(2026-12-12 갱신) I2.1 결과(`design/work/logs/I2.1-2026-12-12.md`)를 검토하고 ① I2.1 로컬 커밋 여부 ② I2 품질 최종 승인 여부 ③ push(실제 GitHub Actions로 D25b 확인) 여부 ④ I3 시작 여부를 결정한다. push·원격 작업과 I3는 별도 승인 전까지 하지 않는다. DemandLab 접근·분석은 I3.
