# Lean PRD Skill — DemandLab 제출 브랜치

이 브랜치는 Claude Code `lean-prd` Skill의 V1 기반과 V1.1 HOLD 기록 개선, 실제 DemandLab 적용 결과를 담는다. 실제 Cycle 1은 사전 동결 증빙 미확인으로 **HOLD**다. 운영자 7명 중 적격 5명, 개인 120분 이상 3명(60%)은 기술통계로 기록했다. 실제 V1.1 cycle 호출로 승인된 Learn을 게시했다. E1-r2는 **NOT_RUN**이다.

| 제출물 | 위치 |
|---|---|
| Skill·참조·템플릿·검증기 | [.claude/skills/lean-prd](.claude/skills/lean-prd/) |
| PRD 12개와 검증 출력 | [docs/prd](docs/prd/) · [VALIDATION.txt](docs/prd/VALIDATION.txt) |
| 실제 Claude 호출 | [Skill 세션](docs/skill-session.md) |
| 인터뷰 및 Cycle 1 | [실행 증빙](experiments/cycle-1/) · [BML 로그](docs/prd/11-bml-log.md) |
| 회고와 제출 상태 | [회고](RETROSPECTIVE.md) · [제출 점검](review/i8-submission/SUBMISSION-CHECK.md) |

로컬 재현 명령

```bash
python3 .claude/skills/lean-prd/scripts/validate_prd.py docs/prd
python3 -m unittest discover -s tests
```
