# 과제 5 제출 가이드 & FAQ

## 1. 저장소 구조

```
<your-repo>/
├── .claude/
│   └── skills/
│       └── lean-prd/
│           ├── SKILL.md
│           ├── references/
│           │   ├── bml-cycle.md
│           │   ├── prd-section-guide.md
│           │   ├── team-and-tech-stack-guide.md
│           │   └── mvp-and-milestone-guide.md
│           ├── assets/
│           │   └── prd-templates/        # 00~11 템플릿
│           └── scripts/
│               └── validate_prd.py
├── .github/
│   ├── ISSUE_TEMPLATE/experiment.md      # 강의 Section 08 템플릿
│   └── workflows/validate-prd.yml        # (가점) PR마다 검증 자동 실행
├── docs/
│   ├── prd/
│   │   ├── 00-overview.md
│   │   ├── 01-problem-and-hypotheses.md
│   │   ├── 02-target-customer.md
│   │   ├── 03-solution-and-mvp.md
│   │   ├── 04-requirements.md
│   │   ├── 05-metrics.md
│   │   ├── 06-experiment-plan.md
│   │   ├── 07-team.md
│   │   ├── 08-tech-stack.md
│   │   ├── 09-milestones.md
│   │   ├── 10-risks-and-pivot.md
│   │   ├── 11-bml-log.md
│   │   └── VALIDATION.txt
│   └── skill-session.md                  # Skill 호출 프롬프트·되물음·답변 요약
├── experiments/
│   └── cycle-1/                          # 설문 결과, 인터뷰 노트, 스크린샷, 랜딩 페이지 소스 등
├── RETROSPECTIVE.md
└── README.md                             # 제품 한 줄 소개 + 실행 방법
```

## 2. 시작하기

```bash
# 1. 스타터 킷을 저장소에 복사
cp -r starter-kit/. <your-repo>/
cd <your-repo>

# 2. Claude Code 실행 후 Skill이 인식되는지 확인
claude
> /lean-prd   # 또는 "PRD 만들어줘" 같은 자연어로 트리거

# 3. 생성 후 검증
python3 .claude/skills/lean-prd/scripts/validate_prd.py docs/prd | tee docs/prd/VALIDATION.txt
```

Skill은 `.claude/skills/<name>/SKILL.md`에 두면 해당 프로젝트에서, `~/.claude/skills/`에 두면 모든 프로젝트에서 인식됩니다. 이 과제에서는 **프로젝트 로컬**(`.claude/skills/`)에 두어 저장소와 함께 제출합니다.

## 3. 제출 방법

1. GitHub 저장소를 생성하고(Private 가능) 교수자·조교 계정을 Collaborator로 초대합니다.
2. D7 중간 점검: 저장소 URL을 LMS에 제출합니다 (평가 아님, 피드백만).
3. D14 최종: `v1.0` 태그를 찍고 저장소 URL + 태그를 LMS에 제출합니다. 이후 커밋은 채점에 반영되지 않습니다.

## 4. FAQ

**Q. Skill을 꼭 Claude Code에서 만들어야 하나요?**
기본은 Claude Code Agent Skill 규격(`SKILL.md` frontmatter + 본문 + 보조 파일)입니다. 다른 도구(Cursor rules, Gemini CLI extensions 등)를 쓰고 싶다면 **동일한 폴더 구조**를 유지하고 `docs/skill-session.md`에 실행 환경을 명시하면 됩니다. 단, 조교가 재현 호출하는 가점(A-4, +3)은 Claude Code 규격에만 적용됩니다.

**Q. PRD 파일이 꼭 12개여야 하나요? 합쳐도 되나요?**
12개 개별 파일이 필수입니다. 이유는 두 가지입니다. 첫째, BML 사이클을 돌리면 가설·MVP 범위·마일스톤처럼 **자주 바뀌는 섹션**과 팀·기술 스택처럼 **드물게 바뀌는 섹션**의 변경 빈도가 다르므로, 파일을 나누면 diff가 읽기 쉽습니다. 둘째, Skill의 `cycle` 모드가 특정 파일만 갱신하도록 설계할 수 있습니다. 필요하면 12개 **외에** 파일을 추가하는 것은 자유입니다 (예: `12-glossary.md`).

**Q. 아이디어가 B2B라서 실제 사용자 5명을 2주 안에 못 구합니다.**
Part C는 "가장 리스크 큰 가설"을 고르는 것이 핵심입니다. B2B라면 "담당자가 이 문제에 돈을 쓸 의향이 있다"는 가설을 **5명에게 15분 인터뷰**로 검증하는 것도 Build-Measure-Learn입니다. 랜딩 페이지에 광고를 돌리거나, 커뮤니티에 글을 올려 반응을 재는 것도 가능합니다. 정 안 되면 가상 데이터를 **명시하고** 제출하세요(C-1 최대 7점).

**Q. 기술 스택 비용은 어디서 확인하나요?**
각 서비스의 공식 pricing 페이지를 직접 확인하고 URL과 확인 일자를 `08-tech-stack.md`에 적으세요. AI가 알려준 가격은 오래됐을 수 있습니다. 이것 자체가 "AI 산출물 검토"의 증빙이 됩니다.

**Q. 1인 프로젝트인데 `07-team.md`에 뭘 적나요?**
"이 제품을 MS3까지 끌고 가려면 필요한 인력 계획"을 적습니다. 본인이 커버할 역할, 도구/서비스로 대체할 역할(예: 디자인 → 템플릿, 백엔드 → BaaS), 외주/채용이 필요한 시점과 우선순위를 명시하세요. 마일스톤별로 팀이 어떻게 변하는지 표로 보여주면 좋습니다.

**Q. Skill이 만든 PRD가 마음에 안 들어서 손으로 다 고쳤습니다. 괜찮나요?**
괜찮지만, 그 경우 **왜 Skill이 틀렸는지**를 Skill 지시문에 반영해서 한 번 더 생성해 보세요. 이 과제는 "좋은 PRD"보다 "좋은 PRD를 만드는 도구"를 평가합니다. 손으로 고친 것과 Skill을 고쳐서 나아진 것의 차이가 `RETROSPECTIVE.md`의 핵심 내용입니다.

**Q. 과제 1에서 만든 MVP를 그대로 쓰면 되나요?**
소재로 쓰는 것은 권장합니다. 다만 과제 1의 문서를 복사해 넣는 것이 아니라, Skill에 그 정보를 입력으로 주고 **PRD를 새로 생성**해야 합니다. 과제 1에서 수집한 사용자 피드백이 있다면 `11-bml-log.md`의 Cycle 0로 기록할 수 있습니다.

**Q. `validate_prd.py`가 실패하는데 규칙이 과한 것 같습니다.**
규칙을 수정해도 됩니다. 단, 왜 완화했는지 스크립트 상단 주석과 `RETROSPECTIVE.md`에 적으세요. 반대로 규칙을 추가하는 것(A-3)은 가점 대상입니다.

**Q. Mermaid 다이어그램을 써도 되나요?**
네. GitHub에서 렌더링되므로 아키텍처(08), 마일스톤 간트(09), BML 흐름(11)에 권장합니다.
