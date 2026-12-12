# 09. 마일스톤

| 제품 | 버전 | 최종 수정 | 관련 가설 |
|---|---|---|---|
| 모임조율(합성) | 0.2 | 2026-12-12 | H1~H3 |

> SYNTHETIC TEST FIXTURE — 테스트용 합성 자료. 실제 제품·사용자·실험 자료가 아니다.

마일스톤은 기능 묶음이 아니라 **검증 단위**다. 종료 조건은 `05-metrics.md` 목표치를 인용한다.

## 1. 마일스톤 개요
| ID | 이름 | 기간 | 검증 가설 | 핵심 산출물 | 종료 조건 | No-Go 시 |
|---|---|---|---|---|---|---|
| MS0 | 문제 검증 | W1~W2 | H1 | Concierge 응답표 | M1 ≥ 70% | P1 |
| MS1 | 가치 검증 | W3~W4 | H2 | 링크 MVP | M2 ≥ 60% | P2 |
| MS2 | 리텐션 검증 | W5~W6 | H2 | 확정 알림 | M3 ≤ 10분 | P2 |
| MS3 | 성장 검증 | W7~W8 | H3 | 초대 링크 | M4 ≥ 30% | P3 |

이력: H4 — Cycle 1(E4)에서 기각되어 현재 마일스톤에서 제외했다.

## 2. 마일스톤 상세
### MS0 — 문제 검증 (W1~W2)
- 검증 가설: H1
- MVP 유형: Concierge
- 산출물: 응답표
- 종료 조건: M1 ≥ 70% (적격 참여자 5명 이상)
- Go: MS1 링크 MVP 착수
- No-Go: M1 < 50% → `10-risks-and-pivot.md` P1. 회색 지대 → 설계 변경 후 1회 재실험
- 담당: PM / 창업자

### MS1 — 가치 검증 (W3~W4)
- 검증 가설: H2
- MVP 유형: Single-feature
- 산출물: 링크 MVP
- 종료 조건: M2 ≥ 60% (적격 참여자 5명 이상)
- Go: MS2 착수
- No-Go: M2 < 40% → P2
- 담당: PM / 창업자

### MS2 — 리텐션 검증 (W5~W6)
- 검증 가설: H2
- MVP 유형: Single-feature
- 산출물: 확정 알림
- 종료 조건: M3 ≤ 10분 (적격 참여자 5명 이상)
- Go: MS3 착수
- No-Go: M3 > 20분 → P2
- 담당: PM / 창업자

### MS3 — 성장 검증 (W7~W8)
- 검증 가설: H3
- MVP 유형: Single-feature
- 산출물: 초대 링크
- 종료 조건: M4 ≥ 30% (적격 참여자 5명 이상)
- Go: C2 확장 검토
- No-Go: M4 < 15% → P3
- 담당: PM / 창업자

## 3. GitHub 매핑
| PRD 요소 | GitHub |
|---|---|
| MS0~MS3 | Milestones (due = 각 2주 종료일) |
| H# | Issue · 라벨 `hypothesis` |
| E# | Issue · 라벨 `experiment` |
| MVP In 기능 | Issue · 라벨 `mvp` · 본문 `Validates: H#` |

## 4. 일정
```mermaid
gantt
  title 모임조율(합성) 마일스톤
  dateFormat YYYY-MM-DD
  section MS0
  문제 검증 :m0, 2027-01-04, 14d
  section MS1
  가치 검증 :m1, after m0, 14d
  section MS2
  리텐션 검증 :m2, after m1, 14d
  section MS3
  성장 검증 :m3, after m2, 14d
```
