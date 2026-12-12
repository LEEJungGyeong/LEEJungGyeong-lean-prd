# 평가·아키텍처 기준 동결 승인 기록 (V1 기준선)

- 날짜: 2026-12-12
- 승인 주체: 사용자 본인 (과제 수행자). Claude Code 채팅에서 직접 응답 "Approve and freeze".
- 승인 질문: "evaluation v0.2와 architecture 11을 V1 기준으로 동결하는 것을 승인하는가?"
- 기록자: Claude Code (AI). 이 문서는 사용자의 실제 응답을 옮긴 것이며 AI가 승인한 것이 아니다.
- 기준 commit: `d637b69` (원본 그대로), 이 기록은 그 다음 commit에 포함.

## 동결 범위

내부 평가 v0.2와 아키텍처(06~10 v0.1 + 11 보완 v0.2)를 V1/V2 공통 비교 기준으로 고정한다. 교수자 공식 문서(`design/official/`)와 스타터 킷은 별도 원본이며 이 동결과 무관하게 우선한다(평가 01 §1·§5).

| 파일 | SHA-256 |
|---|---|
| design/evaluation/README.md | 4fc163a952d84372a8604eca760c727239edb95381db0fd44e8b2f50fff99ed6 |
| design/evaluation/01_ASSIGNMENT_REQUIREMENTS.md | 18305fa2987e13dbe1dceae3c0feef6852c71d0488b82e714c0b5d088ea43dc3 |
| design/evaluation/02_PRD_QUALITY_RUBRIC.md | 88f8fd332ed0ee4bf1c4de7776779028b6419be5eac8a7af2c6c6a92ad95ee10 |
| design/evaluation/03_EVALUATION_PROTOCOL.md | 0f855515f0dbf85aeaea8106f61f4e2285aaddd8a65878f7e0cbcdc3e05a5e9a |
| design/evaluation/04_SKILL_TEST_SPEC.md | 4ad1eefd9181a0911c13a4ef11f5bd1a757d21054c2b926bf98badb411ac0b35 |
| design/evaluation/05_SPEC_REVIEW.md | e9d359ef490563401e25f8ea2e5e8bf2ec6e3974ca0910141806953e8d0e5c05 |
| design/architecture/README.md | 3f60f90173875d05babc00b8e87612514b2e715ee51c56d8d27246b12a699b8b |
| design/architecture/06_SYSTEM_ARCHITECTURE.md | eea28404415cb82790f8379b53524633bf0476bb57431ed686c8a0f241408d4e |
| design/architecture/07_DATA_CONTRACT.md | 2c7fb001923933b5bb6e57aa1c37ae6f44f584b579d2b991dea538c5677a53af |
| design/architecture/08_EXECUTION_WORKFLOW.md | 2b97376640493638431c17384253364625057dff3a0e020dea55744945511a84 |
| design/architecture/09_IMPLEMENTATION_PLAN.md | 759340819751217a58dee82280fb18ac10c8aa504faeab6700347cc31cf69b89 |
| design/architecture/10_DESIGN_REVIEW.md | 59eb2e2bb17dded98ec88630f563e854c8cc71f19fd586def7b3656506686033 |
| design/architecture/11_IMPLEMENTATION_CLARIFICATIONS.md | 6204903fd2f057f252d62dce9987166394594b37f4212414255f238c0573ba00 |

동결 시점 재계산 결과: 13/13 일치 (`design/design-baseline.sha256.json`과 동일).

## 동결된 초기 목표 (실측 결과 아님)

- 내부 평가: 36개 세부 검사(Q01a~Q09d), 필수 세부 검사 13개, Hard Fail 12개, 생성 완료 목표 ≥85점·각 Q 3/4 이상·HF 0.
- 수정 한도: generate/cycle 호출당 자동 수정 2회(최초 생성 제외).
- 시험: 상위 시나리오 41개(S8 + D25 + R8), P0/P1 우선순위(04 §8). 현재 전부 NOT_RUN.
- 공식 원본 상충 해석 SRC-01~06은 평가 01 그대로.

## 변경 규칙

- 이후 이 13개 파일을 바꾸지 않는다. 기준 변경이 필요하면 새 개정 문서를 추가하고(구판 보존), V1·V2를 같은 새 기준으로 다시 평가한다(평가 04 §6, 09 §3).
- 실행 결과에 맞춰 기준을 약화하지 않는다. 해시는 내용 변경 탐지용이며 작성 시점이나 승인 자체의 독립 증명은 아니다.
