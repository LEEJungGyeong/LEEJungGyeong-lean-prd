# DemandLab — Lean PRD와 `lean-prd` Skill

**DemandLab은 소규모 리뷰단 운영자가 상품별 체험 가이드를 만들고, 제출된 리뷰 초안에서 부족한 점을 찾아 보완 요청을 보내도록 돕는 웹 도구입니다.**

이 저장소에는 제품 아이디어를 Build-Measure-Learn 방식의 PRD 12개로 만드는 Claude Code Skill과, 그 Skill을 DemandLab에 적용한 결과가 있습니다. DemandLab 앱의 코드는 포함하지 않습니다.

## 현재 상태

첫 번째 사이클에서 실제 운영자 7명을 인터뷰했습니다. 조건에 맞는 5명 중 3명(60%)이 최근 회차의 검수와 보완 요청에 2시간 이상을 썼고, 기존 통과 기준(60% 이상)과 같은 값이었습니다. 방향은 유지하되 조건을 붙였습니다(**조건부 Persevere**). 5명의 자기 보고이고 사전 동결 증빙이 없어 정식 판정은 HOLD이며, 가설이 검증됐다고 보지 않습니다. 다음에는 운영자가 AI 피드백을 실제로 보내는지 확인할 계획입니다. 자세한 내용은 [BML 로그](docs/prd/11-bml-log.md)에 있습니다.

## Skill 사용법

필요한 것은 [Claude Code](https://claude.com/claude-code)와 Python 3입니다. 저장소 폴더에서 Claude Code를 열면 `.claude/skills/lean-prd/`를 자동으로 인식합니다.

**새 PRD 만들기**

```text
/lean-prd 친구 4명이 싫어하는 메뉴를 제외해 함께 먹을 메뉴를 결정하는 서비스
```

빠진 정보를 최대 5개까지 한 번에 묻고 `docs/prd/`에 12개 파일을 만듭니다. 이미 PRD가 있으면 덮어쓰지 않고 후보본을 만들어 변경 승인을 받습니다.

**실험 결과 반영하기**

```text
/lean-prd cycle
```

실험 결과를 기존 기준과 비교해 Pivot, Persevere, Kill 중 하나를 제안합니다. 사용자가 승인하면 BML 로그와 관련 문서를 갱신합니다.

**형식 검사하기**

```bash
python3 .claude/skills/lean-prd/scripts/validate_prd.py docs/prd
```

## 제출물

| 과제 | 위치 |
|---|---|
| A. Skill | [.claude/skills/lean-prd](.claude/skills/lean-prd/) |
| A. 다른 아이디어로 만든 PRD | [친구끼리 메뉴 정하기](evals/results/I3/S02/final/) · [방송 시청자 참여 게임](evals/results/I3/S03-r2/final/) |
| B. DemandLab PRD 12개 | [docs/prd](docs/prd/) · [검증 결과](docs/prd/VALIDATION.txt) |
| C. 실제 BML 사이클 | [결정과 변경 내용](docs/prd/11-bml-log.md) · [인터뷰 도구](experiments/cycle-1/INTERVIEW-INSTRUMENT.md) · [인터뷰 자료](experiments/cycle-1/collected-evidence/) · [실행 기록](experiments/cycle-1/cycle-run-2026-12-16-v1.2/CYCLE-RECORD.md) |
| D. 회고 | [RETROSPECTIVE.md](RETROSPECTIVE.md) · [Skill Before/After](review/i8-v1.2-strategy/BEFORE-AFTER.md) |
| Skill 호출 기록 | [docs/skill-session.md](docs/skill-session.md) |
