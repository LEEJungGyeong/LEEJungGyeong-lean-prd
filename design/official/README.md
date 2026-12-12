# Week 18 추가 과제 — 과제 5: BML 기반 Lean PRD Skill 구축

AI Open Source Software · Week 18 "Lean Product Development & Lean Startup" 추가 과제 패키지입니다.

## 패키지 구성

```
week18_assignment5_lean_prd_skill/
├── README.md                  ← 이 파일
├── 00_과제명세서.md             ← 학생 배포용 과제 안내 (목표·요구사항·제출물·일정)
├── 01_채점루브릭.md             ← 100점 만점 채점 기준표
├── 02_제출가이드_FAQ.md         ← 저장소 구조, 제출 방법, 자주 묻는 질문
├── starter-kit/               ← 학생 배포용 시작 키트 (그대로 저장소에 복사해서 시작)
│   ├── README.md
│   ├── .claude/skills/lean-prd/
│   │   ├── SKILL.md                      ← TODO가 남아 있는 스켈레톤 (학생이 완성)
│   │   ├── references/                   ← BML·PRD·팀/기술스택·MVP/마일스톤 가이드
│   │   ├── assets/prd-templates/         ← PRD 목차별 MD 템플릿 12종
│   │   └── scripts/validate_prd.py       ← PRD 구조 자동 검증 스크립트
│   ├── .github/ISSUE_TEMPLATE/experiment.md
│   └── docs/prd/README.md
└── reference-example/         ← 교수자용 모범 예시 (강의 자료의 Todo 앱 → "AI 우선순위 Todo" Pivot 시나리오)
    ├── README.md
    ├── .claude/skills/lean-prd/          ← 완성된 SKILL.md + 동일한 references/assets/scripts
    └── docs/prd/                         ← 생성된 PRD 12종 + BML 로그
```

## 배포 방법

1. `00_과제명세서.md`, `01_채점루브릭.md`, `02_제출가이드_FAQ.md`, `starter-kit/`를 학생에게 배포합니다 (LMS 업로드 또는 GitHub Classroom 템플릿 저장소).
2. `reference-example/`는 교수자·조교용입니다. 과제 공개 시점에는 `docs/prd/00-overview.md` 한 개 정도만 "예시 수준" 참고용으로 공개하고, 나머지는 채점 기준 보정(calibration)에 사용하는 것을 권장합니다.
3. 채점 시 `python3 .claude/skills/lean-prd/scripts/validate_prd.py docs/prd`를 먼저 실행하면 구조 누락을 자동으로 걸러낼 수 있습니다.

## 강의 자료와의 연결

| 강의 섹션 | 과제에서 활용되는 지점 |
|---|---|
| 03 Build-Measure-Learn | Skill의 핵심 워크플로우(가설 → Build → Measure → Learn → 결정) |
| 04 MVP | `03-solution-and-mvp.md` — MVP 유형 선택, In/Out 범위 |
| 05 Innovation Accounting / AARRR / Cohort | `05-metrics.md` — NSM, Actionable metrics, 성공 기준 |
| 06 Pivot vs Persevere | `10-risks-and-pivot.md`, `11-bml-log.md` — Pivot 트리거와 결정 기록 |
| 07 실험 프레임워크 | `06-experiment-plan.md` — 실험 설계, 샘플 크기, 기간 |
| 08 GitHub 활용 | Issue 템플릿 연동, 마일스톤 → GitHub Milestones 매핑 |
| 09 Lean Analytics (NSM/OKR) | `05-metrics.md`의 NSM, `09-milestones.md`의 OKR 연결 |
| 10 실습 (Todo 앱 3주 시나리오) | 참고 예시의 소재 (Week 3 Pivot Opt 2 "AI 우선순위 채택"을 이어받음) |
