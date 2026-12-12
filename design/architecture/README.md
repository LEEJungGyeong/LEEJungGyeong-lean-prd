# LeanPRD — 아키텍처 명세 v0.1

- 작성일: 2026-12-12
- 상태: 아키텍처 설계안 / 구현 및 실행 전
- 기준: 교수자 과제 명세·starter-kit, 평가 명세 v0.2 (이 대화에서 진행 승인). 평가 기준 변경 없이 구현 방법을 구체화한다.
- 기준 파일: `lean-prd-evaluation-v0.2.zip` SHA-256 `4e0ed7a8264b59a260e547bebf3303b3f3c6c4b25c54175c1b540f8f8afbe6a8`. 저장소에 반입할 때 ZIP을 풀어 `design/evaluation/`에 원본 6개 문서를 보존하고 개별 파일 해시 및 git commit으로 고정한다.
- 동료 저장소는 문제 사례 확인에만 사용한다. 구현은 교수자 starter-kit부터 시작하며 동료 코드·실험 증빙을 복제하지 않는다.

## 읽기 순서

1. 평가 명세 v0.2의 README 및 01~05.
2. `06_SYSTEM_ARCHITECTURE.md` — 구성 요소, 권한, 파일과 의존 관계, V1/V2 경계.
3. `07_DATA_CONTRACT.md` — 데이터 모델, 판정 규칙, MD 동기화, 불변 스냅샷과 입력/출력 계약.
4. `08_EXECUTION_WORKFLOW.md` — generate/cycle, 품질 관문, 승인, 오류 복귀 및 저장 방식.
5. `09_IMPLEMENTATION_PLAN.md` — 구현 단계, 테스트, CI, V1/V2 비교 및 완료 조건.
6. `10_DESIGN_REVIEW.md` — 주요 설계 결정, 검토 결과, 남은 불확실성.

아키텍처 문서들은 구현 명세이지 Skill 자체나 실행 결과가 아니다. 경로/명령은 구현할 인터페이스다. 모든 시험은 NOT_RUN. 실제 사용한 Claude Code 버전/모델/시간, DemandLab 코드 상태, 실제 실험 가설·고객 확보 가능성은 별도 확인한다. 다음은 이 문서와 원본 평가 기준을 검토하고 Claude Code용 단계별 작업 지시를 작성하는 것이다.
