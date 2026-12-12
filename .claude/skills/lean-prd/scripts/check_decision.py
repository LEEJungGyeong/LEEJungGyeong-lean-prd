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
    - (I2.1) cycle_id = 디렉터리 이름 = analysis.cycle_id, approved_at은 실제 날짜
    - (I2.1) 근거 참조: file:<저장소 상대 경로>는 존재 확인, url:/issue:는 외부 근거로 CHECK(사람 확인) 표시, 그 외 형식 거부
    - (I2.1) 원자료가 분석 후 바뀌었거나 같은 lock·자료로 다시 계산한 결과가 analysis와 다르면 확정 차단
    - (I2.1) 정성 검토 상태(qualitative_review_status) HOLD/INVALID이면 실험 근거로 PERSEVERE/PIVOT/KILL 확정 금지
    - (I2.1) 실험 근거 확정에는 동결된 protocol.md와 확인 가능한 사전 승인 근거(plan approval_ref)가 필요
이 스크립트는 PRD를 수정하지 않는다. 승인 기록의 진위(실제 사람인지), 외부 근거의 내용, 자료의 진위는 확인할 수 없다.

종료 코드: 0 확정 조건 충족 · 1 확정 차단 · 2 호출·경로 오류
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bml_cycle as bc  # noqa: E402
import analyze_cycle  # noqa: E402

QUAL = {"VALID", "NARROWED", "HOLD", "INVALID"}

DECISIONS = {"PERSEVERE", "PIVOT", "KILL", "HOLD", "RERUN"}
REQUIRED = ["cycle_id", "experiment_id", "plan_lock_sha256", "analysis_sha256", "qualitative_review_ref",
            "proposal", "approved_decision", "rationale", "approved_by_role", "approval_ref", "approved_at",
            "changed_sections", "limitations", "evidence_based_validation", "qualitative_review_status"]


def check_ref(name: str, ref, root: Path, errs: list, checks: list) -> Path | None:
    kind, val = bc.ref_kind(ref)
    if kind is None:
        errs.append(f"[REF_INVALID] {name} 형식은 file:<저장소 상대 경로> / url:https://… / issue:<owner/repo>#<번호> → {ref!r}")
    elif kind == "file":
        f = root / val
        if not f.is_file():
            errs.append(f"[REF_NOT_FOUND] {name} 파일 없음: {val} (저장소 루트 기준)")
        else:
            return f
    else:
        checks.append(f"[EXTERNAL_REF] {name}={ref} — 외부 근거는 형식만 확인함, 내용은 사람이 확인")
    return None


def check(cycle: Path, checks: list[str] | None = None) -> list[str]:
    errs: list[str] = []
    checks = checks if checks is not None else []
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
    if d.get("approved_at"):
        try:
            bc.real_date(d["approved_at"], "approved_at")
        except bc.ContractError as e:
            errs.append(f"[FIELDS] {e}")
    if d.get("cycle_id") != cycle.resolve().name or a.get("cycle_id", cycle.resolve().name) != cycle.resolve().name:
        errs.append(f"[CYCLE_MISMATCH] decision.cycle_id {d.get('cycle_id')!r} / analysis.cycle_id {a.get('cycle_id')!r} ≠ 디렉터리 {cycle.resolve().name!r}")
    top = bc.git(["rev-parse", "--show-toplevel"], cycle)
    root = Path(top.stdout.strip()) if top is not None and top.returncode == 0 else Path.cwd()
    qfile = check_ref("qualitative_review_ref", d.get("qualitative_review_ref"), root, errs, checks)
    check_ref("approval_ref", d.get("approval_ref"), root, errs, checks)
    qs = d.get("qualitative_review_status")
    if qs is not None and qs not in QUAL:
        errs.append(f"[FIELDS] qualitative_review_status는 {sorted(QUAL)} 중 하나 → {qs!r}")
    if qfile is not None:
        m = re.search(r"^\s*-?\s*(?:상태|status)\s*:\s*([A-Z]+)", qfile.read_text(encoding="utf-8"), flags=re.M | re.I)
        if m is None:
            checks.append(f"[HUMAN_REVIEW] 정성 검토 파일에 '- 상태: VALID|NARROWED|HOLD|INVALID' 줄이 없음 — decision의 {qs}를 사람이 확인")
        elif m.group(1).upper() != qs:
            errs.append(f"[QUALITATIVE_MISMATCH] 정성 검토 파일 상태 {m.group(1)} ≠ decision.qualitative_review_status {qs}")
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
    # 원자료·분석 재확인: 분석 후 자료가 바뀌었으면 그 분석과 승인 기록을 그대로 쓸 수 없다
    ih = a.get("input_hashes") or {}
    if a.get("validity") == "VALID" and not ih:
        errs.append("[INPUT_CHANGED] analysis.input_hashes 없음 — 분석에 쓴 원자료를 확인할 수 없음")
    for n, h in ih.items():
        if not (cycle / n).is_file() or bc.sha256_file(cycle / n) != h:
            errs.append(f"[INPUT_CHANGED] {n}이 분석 이후 바뀌었거나 없음 — 다시 분석하고 다시 승인받아야 함")
    try:
        re_doc, _c = analyze_cycle.analyze(cycle, None, [])
        key = lambda x: (x.get("validity"), x.get("combined_status"), [(r.get("metric_id"), r.get("status"), r.get("value_exact")) for r in x.get("metrics") or []])
        if key(re_doc) != key(a):
            errs.append(f"[ANALYSIS_STALE] 같은 lock·자료로 다시 계산한 결과({re_doc.get('validity')}/{re_doc.get('combined_status')})가 analysis.json({a.get('validity')}/{a.get('combined_status')})과 다름")
    except Exception as ex:  # 재계산 실패도 확정 근거가 될 수 없다
        errs.append(f"[ANALYSIS_STALE] 재계산 실패: {ex}")
    for c in a.get("human_checks") or []:
        checks.append(f"[HUMAN_REVIEW] (동결 시) {c}")
    if d.get("evidence_based_validation") is True:
        if qs in ("HOLD", "INVALID") and d.get("approved_decision") not in ("HOLD", "RERUN"):
            errs.append(f"[QUALITATIVE_NOT_VALID] 정성 검토 {qs} — 실험 근거로 {d.get('approved_decision')} 확정 불가(HOLD/RERUN 또는 전략 판단 false로 따로 기록)")
        try:
            lk = bc.load_json(lock)
        except bc.ContractError as e:
            lk = {}
            errs.append(f"[LOCK_HASH] {e}")
        if lk.get("protocol_sha256") is None:
            errs.append("[NO_PROTOCOL] 동결 시 protocol.md가 없었음 — 사전 승인된 기준 문서를 확인할 수 없어 실험 근거 확정 불가")
        elif not (cycle / "protocol.md").is_file() or bc.sha256_file(cycle / "protocol.md") != lk["protocol_sha256"]:
            errs.append("[NO_PROTOCOL] protocol.md가 동결 시와 다르거나 없음")
        apref = ((lk.get("plan") or {}).get("approval") or {}).get("approval_ref")
        check_ref("plan approval.approval_ref(사전 승인)", apref, root, errs, checks)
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
    checks: list[str] = []
    errs = check(cycle, checks)
    for e in errs:
        print("FAIL ", e)
    for c in checks:
        print("CHECK", c)
    if errs:
        print(f"\n결과: 확정 차단 ({len(errs)}건) — PRD 갱신 금지")
        return 1
    print("결과: 확정 조건 충족 — 다음은 변경 보호 절차(후보본→검증→diff 승인→게시)로 PRD 갱신")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
