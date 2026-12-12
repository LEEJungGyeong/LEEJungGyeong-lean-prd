#!/usr/bin/env python3
"""freeze_experiment.py — 실험 전 기준을 plan.lock.json으로 동결한다 (V1, I2).

사용법:
    python3 freeze_experiment.py --source <plan.json> --experiment E1 --out <cycle_dir> --prd <prd_dir>

하는 일:
    1. plan.json 계약 검사 (07 §4·§7, AR03~AR06) — 형식·방향·결합·표본·관찰 기간·사람 승인
    2. 현재 PRD(05 계약·06 실험 블록·06 §3)와 값·단위·방향·대상·표본·결합 대조 (07 §1 V1)
    3. 표준 canonical JSON 바이트로 plan.lock.json 과 plan.lock.sha256 작성. 이미 있으면 거부

하지 않는 것: git commit(사용자가 직접), 실제 승인 진위 확인, PRD 수정.
종료 코드: 0 동결 완료 · 1 계약/대조 실패 또는 기존 lock 존재 · 2 호출·경로 오류
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bml_cycle as bc  # noqa: E402
import prd_rules  # noqa: E402

AGG_RE = r"\b(proportion|mean|count)\b"


def crosscheck_prd(plan: dict, info: dict, prd_dir: Path) -> list[str]:
    import re

    errs: list[str] = []
    p = prd_rules.Prd(prd_dir)
    e = plan["experiment"]
    eid = e["id"]
    for h in e["hypothesis_ids"]:
        if p.status.get(h) != "활성":
            errs.append(f"PRD 01 §3: {h} 상태가 [활성]이 아님 → {p.status.get(h)!r}")
    block = next((b for b in p.e_blocks if b[0] == eid), None)
    if block is None:
        errs.append(f"PRD 06 §2: '### {eid} — …' 블록 없음")
        kv = {}
    else:
        kv = prd_rules.kv_lines(block[2])
    for mid in info["decision"]:
        m = info["metrics"][mid]
        c = p.contracts.get(mid)
        if c is None:
            errs.append(f"PRD 05: {mid} 판정 지표 계약 없음")
            continue
        unit = bc.UNIT_FROM_MD.get(prd_rules.clean(c.get("단위", "")), "?")
        if unit != m["unit"]:
            errs.append(f"{mid} 단위: plan {m['unit']} ≠ PRD '{c.get('단위')}'")
        ps, fl = p.contract_thresholds(mid)
        for label, t, want in (("통과", ps, m["pass"]), ("실패", fl, m["fail"])):
            if not t or t[0] != want["op"] or t[1] != bc.dec(want["value"], mid):
                errs.append(f"{mid} {label} 경계: plan {want['op']} {want['value']} ≠ PRD 05 계약 {prd_rules.fmt(t)}")
        if prd_rules.clean(c.get("관찰 단위", "")) != m["observation_unit"]:
            errs.append(f"{mid} 관찰 단위: plan {m['observation_unit']} ≠ PRD '{c.get('관찰 단위')}'")
        agg = re.search(AGG_RE, c.get("집계 방식", ""))
        if not agg or agg.group(1) != m["aggregation"] or (m.get("weighting") and m["weighting"] not in c.get("집계 방식", "")):
            errs.append(f"{mid} 집계: plan {m['aggregation']}/{m.get('weighting')} ≠ PRD '{c.get('집계 방식')}'")
        cseg = set(re.findall(r"(?<![A-Za-z0-9_])C\d+(?!\d)", c.get("대상 세그먼트", "")))
        if cseg and cseg != set(e["target_segment_ids"]):
            errs.append(f"{mid} 대상 세그먼트: plan {e['target_segment_ids']} ≠ PRD 05 계약 {sorted(cseg)}")
        rows06 = [x for x in p.judge if x[0] == eid and prd_rules.clean(x[1]) == mid]
        if not rows06:
            errs.append(f"PRD 06 §3: {eid} {mid} 판단 기준 행 없음")
    if kv:
        seg = set(re.findall(r"(?<![A-Za-z0-9_])C\d+(?!\d)", kv.get("대상 세그먼트", "")))
        if seg != set(e["target_segment_ids"]):
            errs.append(f"대상 세그먼트: plan {e['target_segment_ids']} ≠ PRD 06 {eid} {sorted(seg)}")
        mp = re.match(r"\s*(\d+)", kv.get("최소 참여자", ""))
        if not mp or int(mp.group(1)) != e["min_participants"]:
            errs.append(f"최소 참여자: plan {e['min_participants']} ≠ PRD 06 {eid} '{kv.get('최소 참여자')}'")
        mo = {k: int(v) for k, v in re.findall(r"(M\d+)\s*=\s*(\d+)", kv.get("최소 관찰 수", ""))}
        if mo != e["min_observations_by_metric"]:
            errs.append(f"최소 관찰 수: plan {e['min_observations_by_metric']} ≠ PRD 06 {eid} {mo}")
        kind = re.search(r"\b(primary_guardrails|all|any)\b", kv.get("결합 규칙", ""))
        if not kind or kind.group(1) != e["combination"]["kind"]:
            errs.append(f"결합 규칙: plan {e['combination']['kind']} ≠ PRD 06 {eid} '{kv.get('결합 규칙')}'")
    return errs


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--out", required=True, help="cycle 디렉터리 (예: experiments/cycle-1)")
    ap.add_argument("--prd", required=True, help="대조할 PRD 디렉터리 (예: docs/prd)")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    src, out, prd = Path(a.source), Path(a.out), Path(a.prd)
    if not src.is_file() or not prd.is_dir():
        print(f"ERROR 경로 없음: source={src} prd={prd}")
        return 2
    out.mkdir(parents=True, exist_ok=True)
    lock_path, sha_path = out / "plan.lock.json", out / "plan.lock.sha256"
    if lock_path.exists() or sha_path.exists():
        print(f"FAIL [FREEZE_EXISTS] {lock_path} 가 이미 있음 — 과거 기준은 덮어쓰지 않는다. 재실험은 새 cycle 디렉터리")
        return 1
    try:
        plan = bc.load_json(src)
        info = bc.validate_plan(plan)
    except bc.ContractError as e:
        print(f"FAIL [PLAN_CONTRACT] {e}")
        return 1
    if plan["experiment"]["id"] != a.experiment:
        print(f"FAIL [PLAN_CONTRACT] --experiment {a.experiment} ≠ plan experiment.id {plan['experiment']['id']}")
        return 1
    errs = crosscheck_prd(plan, info, prd)
    if errs:
        for x in errs:
            print(f"FAIL [PRD_MISMATCH] {x}")
        print(f"\n결과: 동결 거부 — PRD와 계획 불일치 {len(errs)}건")
        return 1
    head = bc.git(["rev-parse", "HEAD"], out)
    protocol = out / "protocol.md"
    lock = {
        "lock_schema_version": bc.SCHEMA_VERSION,
        "experiment_id": a.experiment,
        "plan": plan,
        "metric_definition_hashes": {m: bc.metric_def_hash(info["metrics"][m]) for m in info["decision"]},
        "source_commit": head.stdout.strip() if head is not None and head.returncode == 0 else None,
        "protocol_sha256": bc.sha256_file(protocol) if protocol.exists() else None,
        "approval_ref": plan["approval"]["approval_ref"],
    }
    b = bc.canonical_bytes(lock)
    digest = bc.sha256_bytes(b)
    lock_path.write_bytes(b)
    sha_path.write_text(f"{digest}  plan.lock.json\n", encoding="utf-8")
    print(f"ok   [FREEZE] {lock_path} 작성 (sha256 {digest})")
    if lock["protocol_sha256"] is None:
        print("WARN [FREEZE] protocol.md 없음 — 사람이 읽는 실험 프로토콜을 함께 남길 것")
    print("다음: 자료 수집 전에 plan.lock.json·plan.lock.sha256을 git commit 하세요(사용자 지시로). 커밋이 없으면 분석은 HOLD.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
