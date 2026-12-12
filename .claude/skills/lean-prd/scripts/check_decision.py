#!/usr/bin/env python3
"""check_decision.py — 사람 승인 기록(decision.json)이 확정 조건을 갖췄는지 검사한다 (V1, I2).

사용법:
    python3 check_decision.py <cycle_dir>

cycle_dir에 plan.lock.json, plan.lock.sha256, analysis.json, decision.json 이 있어야 한다.
분석 결과(제안)와 사업 결정(승인)을 분리한다:
    - decision.json이 없으면 확정 차단 (제안 상태 유지)
    - 승인자 역할·승인 근거·승인일·정성 검토 참조 필수, AI는 승인자가 될 수 없음
    - lock/analysis 해시가 실제 파일과 같아야 함
    - evidence_based_validation=true(실험 근거 결정)이면 analysis.validity=VALID이고 결정이 제안 또는 HOLD여야 함.
      승인을 받아도 무효 실험은 유효해지지 않는다. 그 외 결정은 evidence_based_validation=false(전략 판단)로 따로 기록
이 스크립트는 PRD를 수정하지 않는다. 승인 기록의 진위(실제 사람인지)는 확인할 수 없다.

종료 코드: 0 확정 조건 충족 · 1 확정 차단 · 2 호출·경로 오류
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bml_cycle as bc  # noqa: E402

DECISIONS = {"PERSEVERE", "PIVOT", "KILL", "HOLD", "RERUN"}
REQUIRED = ["cycle_id", "experiment_id", "plan_lock_sha256", "analysis_sha256", "qualitative_review_ref",
            "proposal", "approved_decision", "rationale", "approved_by_role", "approval_ref", "approved_at",
            "changed_sections", "limitations", "evidence_based_validation"]


def check(cycle: Path) -> list[str]:
    errs: list[str] = []
    lock, sha, ana, dec = (cycle / n for n in ("plan.lock.json", "plan.lock.sha256", "analysis.json", "decision.json"))
    for f in (lock, sha, ana):
        if not f.is_file():
            errs.append(f"[MISSING] {f.name} 없음")
    if not dec.is_file():
        errs.append("[NO_APPROVAL] decision.json 없음 — 분석은 제안 상태이며 확정할 수 없음")
    if errs:
        return errs
    try:
        d = bc.load_json(dec)
        a = bc.load_json(ana)
    except bc.ContractError as e:
        return [f"[JSON] {e}"]
    missing = [k for k in REQUIRED if k not in d or d[k] in ("", None)]
    if missing:
        errs.append(f"[FIELDS] 필수 필드 누락·공란: {', '.join(missing)}")
    role = str(d.get("approved_by_role", ""))
    if role and bc.AI_ROLE_RE.search(role):
        errs.append(f"[AI_APPROVER] AI는 승인자가 될 수 없음 → {role!r}")
    if d.get("approved_at") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d["approved_at"])):
        errs.append("[FIELDS] approved_at은 YYYY-MM-DD")
    if d.get("approved_decision") not in DECISIONS:
        errs.append(f"[FIELDS] approved_decision은 {sorted(DECISIONS)} 중 하나 → {d.get('approved_decision')!r}")
    if not isinstance(d.get("evidence_based_validation"), bool):
        errs.append("[FIELDS] evidence_based_validation는 true/false")
    for k in ("changed_sections", "limitations"):
        if k in d and not isinstance(d[k], list):
            errs.append(f"[FIELDS] {k}는 배열")
    lock_sha = bc.sha256_file(lock)
    rec = (sha.read_text(encoding="utf-8").split() or [""])[0]
    if lock_sha != rec:
        errs.append("[LOCK_HASH] plan.lock.json 해시가 plan.lock.sha256과 다름")
    if d.get("plan_lock_sha256") != lock_sha:
        errs.append("[LOCK_HASH] decision.plan_lock_sha256 ≠ 실제 lock 해시")
    if a.get("lock_sha256") != lock_sha:
        errs.append("[LOCK_HASH] analysis.lock_sha256 ≠ 실제 lock 해시")
    if d.get("analysis_sha256") != bc.sha256_file(ana):
        errs.append("[ANALYSIS_HASH] decision.analysis_sha256 ≠ 실제 analysis.json 해시")
    if d.get("experiment_id") != a.get("experiment_id"):
        errs.append("[MISMATCH] experiment_id 불일치")
    if d.get("proposal") != a.get("proposal"):
        errs.append(f"[MISMATCH] decision.proposal {d.get('proposal')!r} ≠ analysis.proposal {a.get('proposal')!r}")
    if a.get("decision_final") is not False:
        errs.append("[ANALYSIS] analysis.decision_final은 false여야 함")
    if d.get("evidence_based_validation") is True:
        if a.get("validity") != "VALID":
            errs.append(f"[INVALID_EXPERIMENT] 실험 상태 {a.get('validity')} — 승인으로 유효해지지 않음. 실험 근거 결정 불가(전략 판단이면 evidence_based_validation=false)")
        elif d.get("approved_decision") not in (a.get("proposal"), "HOLD", "RERUN"):
            errs.append(f"[NOT_EVIDENCE] 결정 {d.get('approved_decision')} ≠ 제안 {a.get('proposal')} — 실험 근거가 아니면 evidence_based_validation=false로 전략 판단을 따로 기록")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    cycle = Path(argv[0])
    if not cycle.is_dir():
        print(f"ERROR 디렉터리 없음: {cycle}")
        return 2
    errs = check(cycle)
    for e in errs:
        print("FAIL ", e)
    if errs:
        print(f"\n결과: 확정 차단 ({len(errs)}건) — PRD 갱신 금지")
        return 1
    print("결과: 확정 조건 충족 — 다음은 변경 보호 절차(후보본→검증→diff 승인→게시)로 PRD 갱신")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
