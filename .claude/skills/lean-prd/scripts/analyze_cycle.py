#!/usr/bin/env python3
"""analyze_cycle.py — 동결된 기준(plan.lock.json)으로만 실험 결과를 계산한다 (V1, I2).

사용법:
    python3 analyze_cycle.py <cycle_dir> --out <analysis.json> [--prd <prd_dir>] [--prior <analysis.json> ...]

판정 순서 (뒤 단계는 앞 단계의 HOLD/INVALID를 통과로 바꾸지 못한다):
    1. 사전 기준 무결성: lock 해시·canonical 형식, git 동결 증거(자료보다 먼저 커밋, 이후 불변)
    2. 자료 무결성: 필수 열, 중복 참여자/관찰, 미정의 ID, 0/1 아닌 값, 결측, 허용 범위, 관찰 기간, 실제/가상 불일치
    3. 적격성: 실제·적격·동의·완료·대상 세그먼트, 지표별 고유 참여자 ≥ max(5, 계획 최소), 관찰 수 ≥ 계획
    4. 정량: 반올림 전 정확한 분수로 PASS/FAIL/GREY, 사전 결합 규칙
    5. 제안: PERSEVERE / PIVOT(사전 트리거 충족) / HOLD(재실험·보류) / SIMULATED. KILL은 자동 제안하지 않음
현재 PRD(--prd)의 기준이 lock과 다르면 이슈로만 보고하고 판정에는 lock만 쓴다.
결과는 제안이며 decision_final=false. PRD를 수정하지 않는다. 정성 의미는 판단하지 않는다.

종료 코드: 0 분석 산출(HOLD/SIMULATED/INVALID 상태 포함) · 1 lock 변조·계약/구조 오류 · 2 호출·경로 오류
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bml_cycle as bc  # noqa: E402

P_COLS = ["participant_id", "segment_id", "is_virtual", "eligible", "eligibility_reason", "consent_recorded", "completed"]
O_COLS = ["participant_id", "metric_id", "observation_id", "value", "observed_at", "is_virtual"]
SCALE = {"percent": Fraction(100), "ratio": Fraction(1)}


class Analysis:
    def __init__(self):
        self.issues: list[dict] = []
        self.excluded: list[dict] = []

    def issue(self, code: str, severity: str, detail: str):
        self.issues.append({"code": code, "severity": severity, "detail": detail})

    def worst(self) -> str:
        sev = {i["severity"] for i in self.issues}
        return "INVALID" if "INVALID" in sev else "HOLD" if "HOLD" in sev else "VALID"


def read_csv(path: Path, cols: list[str]) -> list[dict]:
    if not path.is_file():
        raise bc.ContractError(f"{path.name} 없음")
    with path.open(encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        missing = [c for c in cols if c not in (rd.fieldnames or [])]
        if missing:
            raise bc.ContractError(f"{path.name}: 필수 열 없음 {missing}")
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in rd]


def is01(v: str) -> bool:
    return v in ("0", "1")


def compute(metric: dict, obs: list[dict]) -> Fraction:
    agg, w = metric["aggregation"], metric.get("weighting")
    if agg == "count":
        if metric["count_key"] == "participant":
            return Fraction(len({o["participant_id"] for o in obs}))
        return Fraction(len(obs))
    vals = [(o["participant_id"], Fraction(bc.dec(o["value"], "value"))) for o in obs]
    if w == "per_participant":
        by = defaultdict(list)
        for pid, v in vals:
            by[pid].append(v)
        res = sum((sum(v) / len(v) for v in by.values()), Fraction(0)) / len(by)
    else:
        res = sum((v for _p, v in vals), Fraction(0)) / len(vals)
    return res * SCALE[metric["unit"]] if agg == "proportion" else res


def analyze(cycle: Path, prd: Path | None, priors: list[Path]) -> tuple[dict, int]:
    A = Analysis()
    lock_path, sha_path = cycle / "plan.lock.json", cycle / "plan.lock.sha256"
    if not lock_path.is_file() or not sha_path.is_file():
        A.issue("NO_FREEZE_EVIDENCE", "HOLD", "plan.lock.json 또는 plan.lock.sha256 없음 — 사전 기준 미확인")
        return result(A, None, None, {}, {}, None, "HOLD", None), 0
    raw = lock_path.read_bytes()
    digest = bc.sha256_bytes(raw)
    recorded = sha_path.read_text(encoding="utf-8").split()[0] if sha_path.read_text(encoding="utf-8").split() else ""
    exit_code = 0
    try:
        lock = bc.load_json_bytes(raw)
        if bc.canonical_bytes(lock) != raw:
            raise bc.ContractError("plan.lock.json이 canonical 바이트가 아님(수동 편집 의심)")
        plan = lock["plan"]
        info = bc.validate_plan(plan)
    except (bc.ContractError, KeyError, TypeError) as e:
        A.issue("LOCK_CONTRACT", "INVALID", str(e))
        return result(A, digest, None, {}, {}, None, "INVALID", None), 1
    if digest != recorded:
        A.issue("LOCK_HASH_MISMATCH", "INVALID", f"lock sha256 {digest} ≠ 기록 {recorded} — 동결 후 기준 변경")
        exit_code = 1
    for name, h in lock.get("metric_definition_hashes", {}).items():
        if bc.metric_def_hash(info["metrics"][name]) != h:
            A.issue("METRIC_HASH_MISMATCH", "INVALID", f"{name} 정의 해시 불일치")
            exit_code = 1

    proto, proto_hash = cycle / "protocol.md", lock.get("protocol_sha256")
    if proto_hash is None:
        A.issue("PROTOCOL_NOT_IN_LOCK", "INFO", "동결 시 protocol.md 없음 — 사람이 읽는 인용본의 변경은 추적되지 않음")
    elif not proto.exists() or bc.sha256_file(proto) != proto_hash:
        A.issue("PROTOCOL_CHANGED_AFTER_FREEZE", "INVALID", "protocol.md가 동결 시 해시와 다르거나 없음 — 동결 후 기준 문서 변경")
        exit_code = 1

    p_path, o_path = cycle / "participants.csv", cycle / "observations.csv"
    ev, ev_issues = bc.freeze_evidence(cycle, [p_path, o_path])
    for i in ev_issues:
        A.issue(i["code"], i["severity"], i["detail"])
        if i["code"] == "LOCK_CHANGED_AFTER_FREEZE":
            exit_code = 1
    inputs = {}
    try:
        parts = read_csv(p_path, P_COLS)
        obs = read_csv(o_path, O_COLS)
        inputs = {p_path.name: bc.sha256_file(p_path), o_path.name: bc.sha256_file(o_path)}
    except bc.ContractError as e:
        A.issue("DATA_STRUCTURE", "INVALID", str(e))
        return result(A, digest, plan, {}, inputs, ev, "INVALID", None), 1

    e = plan["experiment"]
    seg_ids = {s["id"] for s in plan["segments"]}
    start, end = info["window"]
    metrics = info["metrics"]
    decision = info["decision"]

    # --- 참여자 무결성 ---
    pmap = {}
    for row in parts:
        pid = row["participant_id"]
        if not pid:
            A.issue("MISSING_FIELD", "HOLD", "participant_id 공란 행")
            continue
        if pid in pmap:
            A.issue("DUPLICATE_PARTICIPANT", "HOLD", f"참여자 {pid} 중복 행 — 고유 수로만 집계, 사전 규약 없어 보류")
            continue
        bad = [k for k in ("is_virtual", "eligible", "consent_recorded", "completed") if not is01(row[k])]
        if bad:
            A.issue("INVALID_BOOLEAN", "HOLD", f"참여자 {pid}: 0/1 아닌 값 {bad}")
            continue
        if row["segment_id"] not in seg_ids:
            A.issue("UNKNOWN_SEGMENT", "HOLD", f"참여자 {pid}: 정의되지 않은 세그먼트 {row['segment_id']!r}")
            continue
        pmap[pid] = row

    def eligible(row) -> tuple[bool, str]:
        if row["eligible"] != "1":
            return False, "eligible=0"
        if row["segment_id"] not in e["target_segment_ids"]:
            return False, f"대상 세그먼트 아님({row['segment_id']})"
        if e["eligibility"]["require_consent"] and row["consent_recorded"] != "1":
            return False, "동의 기록 없음"
        if e["eligibility"]["require_completed"] and row["completed"] != "1":
            return False, "미완료"
        return True, ""

    real_elig, virt_elig = set(), set()
    for pid, row in pmap.items():
        ok, why = eligible(row)
        if not ok:
            A.excluded.append({"participant_id": pid, "reason": why})
            if row["eligible"] == "1" and why.startswith("대상 세그먼트"):
                A.issue("SEGMENT_NOT_TARGET", "INFO", f"참여자 {pid}: eligible=1이지만 {why} — 제외")
            continue
        (virt_elig if row["is_virtual"] == "1" else real_elig).add(pid)

    # --- 관찰 무결성 ---
    keys = set()
    per_unit = defaultdict(int)
    clean_obs = {"real": defaultdict(list), "virtual": defaultdict(list)}
    for o in obs:
        pid, mid, oid = o["participant_id"], o["metric_id"], o["observation_id"]
        key = (pid, mid, oid)
        if pid not in pmap:
            A.issue("UNKNOWN_PARTICIPANT", "HOLD", f"관찰 {key}: participants.csv에 없는 참여자")
            continue
        if mid not in metrics:
            A.issue("UNKNOWN_METRIC", "HOLD", f"관찰 {key}: lock에 없는 지표")
            continue
        if not oid:
            A.issue("MISSING_FIELD", "HOLD", f"관찰 {key}: observation_id 공란")
            continue
        if key in keys:
            A.issue("DUPLICATE_OBSERVATION", "HOLD", f"관찰 키 {key} 중복")
            continue
        keys.add(key)
        if not is01(o["is_virtual"]):
            A.issue("INVALID_BOOLEAN", "HOLD", f"관찰 {key}: is_virtual 0/1 아님")
            continue
        if o["is_virtual"] != pmap[pid]["is_virtual"]:
            A.issue("VIRTUAL_MISMATCH", "INVALID", f"관찰 {key}: 참여자와 관찰의 is_virtual 불일치")
            continue
        try:
            t = bc.parse_time(o["observed_at"], "observed_at")
        except bc.ContractError as ex:
            A.issue("INVALID_TIMESTAMP", "HOLD", f"관찰 {key}: {ex}")
            continue
        if not (start <= t < end):
            if e["out_of_window_policy"] == "exclude":
                A.excluded.append({"observation": list(key), "reason": "관찰 기간 밖(사전 규칙: 제외)"})
            else:
                A.issue("OUT_OF_WINDOW", "HOLD", f"관찰 {key}: 관찰 기간 밖 {o['observed_at']}")
            continue
        m = metrics[mid]
        if o["value"] == "":
            if m["missing_policy"] == "exclude":
                A.excluded.append({"observation": list(key), "reason": "결측(사전 규칙: 제외)"})
            else:
                A.issue("MISSING_VALUE", "HOLD", f"관찰 {key}: 값 결측 — 사전 규칙 hold")
            continue
        if m["aggregation"] == "proportion":
            if not is01(o["value"]):
                A.issue("INVALID_VALUE", "HOLD", f"관찰 {key}: proportion 관찰은 0/1만 → {o['value']!r}")
                continue
        elif m["aggregation"] == "mean":
            try:
                v = bc.dec(o["value"], "value")
            except bc.ContractError as ex:
                A.issue("INVALID_VALUE", "HOLD", f"관찰 {key}: {ex}")
                continue
            r = m["observation_range"]
            if not (bc.dec(r["min"], "min") <= v <= bc.dec(r["max"], "max")):
                A.issue("OUT_OF_RANGE", "HOLD", f"관찰 {key}: 값 {v}가 허용 범위 {r['min']}~{r['max']} 밖")
                continue
        if m["observation_unit"] == "participant":
            per_unit[(pid, mid)] += 1
            if per_unit[(pid, mid)] > 1:
                A.issue("DUPLICATE_OBSERVATION", "HOLD", f"{mid}은 참여자 단위인데 {pid} 관찰이 2개 이상")
                continue
        group = "virtual" if o["is_virtual"] == "1" else "real"
        if pid not in (virt_elig if group == "virtual" else real_elig):
            A.excluded.append({"observation": list(key), "reason": "부적격 참여자"})
            continue
        clean_obs[group][mid].append(o)

    min_p = max(5, e["min_participants"])
    counts = {
        "total": len(parts), "unique_participants": len(pmap),
        "real": sum(1 for r in pmap.values() if r["is_virtual"] == "0"),
        "virtual": sum(1 for r in pmap.values() if r["is_virtual"] == "1"),
        "eligible_real": len(real_elig), "eligible_virtual": len(virt_elig),
        "min_participants_effective": min_p, "valid_by_metric": {},
    }
    if not real_elig and not pmap:
        A.issue("NO_DATA", "HOLD", "참여자 자료 없음")

    def metric_block(group: str):
        out, statuses = [], {}
        for mid in decision:
            m = metrics[mid]
            lst = clean_obs[group][mid]
            n_p, n_o = len({o["participant_id"] for o in lst}), len(lst)
            row = {"metric_id": mid, "unit": m["unit"], "n_participants": n_p, "n_observations": n_o,
                   "value": None, "status": None, "reason": ""}
            if n_o:
                v = compute(m, lst)
                row["value"] = bc.frac_str(v)
                row["value_exact"] = f"{v.numerator}/{v.denominator}"
                lo, hi = bc.dec(m["valid_range"]["min"], "min"), bc.dec(m["valid_range"]["max"], "max")
                if not (Fraction(lo) <= v <= Fraction(hi)):
                    row["status"], row["reason"] = "INVALID", "RESULT_OUT_OF_RANGE"
                else:
                    row["status"] = bc.classify(v, m)
            if n_p < min_p:
                row["status"], row["reason"] = "INVALID", f"INSUFFICIENT_PARTICIPANTS ({n_p} < {min_p})"
            elif n_o < e["min_observations_by_metric"][mid]:
                row["status"], row["reason"] = "INVALID", f"INSUFFICIENT_OBSERVATIONS ({n_o} < {e['min_observations_by_metric'][mid]})"
            elif row["status"] is None:
                row["status"], row["reason"] = "INVALID", "NO_OBSERVATIONS"
            statuses[mid] = row["status"]
            out.append(row)
        return out, statuses

    rows, statuses = metric_block("real")
    virtual_only = counts["real"] == 0 and counts["virtual"] > 0
    for row in rows:
        counts["valid_by_metric"][row["metric_id"]] = {"participants": row["n_participants"], "observations": row["n_observations"]}
        if row["status"] == "INVALID" and not virtual_only:
            sev = "INVALID" if row["reason"] == "RESULT_OUT_OF_RANGE" else "HOLD"
            A.issue("INSUFFICIENT_SAMPLE" if sev == "HOLD" else "RESULT_OUT_OF_RANGE", sev, f"{row['metric_id']}: {row['reason']}")

    simulated = None
    if virt_elig:
        vrows, vstat = metric_block("virtual")
        simulated = {"note": "가상 자료 별도 집계 — 실제 결정 근거 아님", "metrics": vrows,
                     "combined_status": bc.combine(vstat, e["combination"])}
        A.issue("VIRTUAL_SEPARATED", "INFO", f"가상 참여자 {len(virt_elig)}명은 실제 집계에서 제외")

    # --- 현재 PRD 기준 대조 (정보) ---
    if prd is not None:
        try:
            import prd_rules
            p = prd_rules.Prd(prd)
            for mid in decision:
                m = metrics[mid]
                ps, fl = p.contract_thresholds(mid)
                cur = (ps and (ps[0], ps[1]), fl and (fl[0], fl[1]))
                frozen = ((m["pass"]["op"], bc.dec(m["pass"]["value"], "")), (m["fail"]["op"], bc.dec(m["fail"]["value"], "")))
                if cur != frozen:
                    A.issue("PRD_CRITERIA_DIFFER", "INFO",
                            f"{mid}: 현재 PRD 기준 {prd_rules.fmt(ps)} / {prd_rules.fmt(fl)} ≠ 동결 기준 — 판정은 동결 기준만 사용, 현재 PRD 기준을 실험 당시 기준으로 쓰지 않음")
        except Exception as ex:  # PRD 대조 실패는 판정을 바꾸지 않는다
            A.issue("PRD_CHECK_ERROR", "INFO", f"PRD 대조 실패: {ex}")

    validity = A.worst()
    if validity == "VALID" and virtual_only:
        validity = "SIMULATED"
    if validity != "VALID":
        for row in rows:
            if row["status"] != "INVALID":
                row["reason"] = (row["reason"] + "; " if row["reason"] else "") + f"계산값은 참고용 — 실험 상태 {validity}"
                row["status"] = "INVALID"
        combined = "INVALID"
    else:
        combined = bc.combine(statuses, e["combination"])

    proposal, reason, pivot_id = propose(validity, combined, statuses, plan, lock, priors, A)
    out = result(A, digest, plan, counts, inputs, ev, validity, rows)
    out.update({"combined_status": combined, "proposal": proposal, "proposal_reason": reason,
                "pivot_id": pivot_id, "simulated": simulated,
                "metric_definition_hashes": lock.get("metric_definition_hashes", {})})
    return out, exit_code


def propose(validity, combined, statuses, plan, lock, priors, A):
    if validity == "SIMULATED":
        return "SIMULATED", "가상 자료만 있음 — 실제 결정 근거 아님", None
    if validity != "VALID":
        return "HOLD", f"실험 상태 {validity} — 정량 결과와 무관하게 보류/재실험", None
    if plan.get("kill_rules"):
        A.issue("KILL_MANUAL_ONLY", "INFO", "Kill 규칙은 자동 판정하지 않음 — 사람이 증거를 검토")
    if combined == "PASS":
        return "PERSEVERE", "사전 결합 규칙 통과 — 승인 전 미확정", None
    want = "FAIL" if combined == "FAIL" else "GREY"
    hashes = lock.get("metric_definition_hashes", {})
    prior_docs = []
    for pth in priors:
        try:
            prior_docs.append(json.loads(Path(pth).read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError) as ex:
            A.issue("PRIOR_UNREADABLE", "INFO", f"이전 분석 {pth} 읽기 실패: {ex} — 연속 집계에서 제외")
    for t in plan.get("triggers") or []:
        if t["condition"].upper() != want or statuses.get(t["metric_id"]) != want:
            continue
        n = 1
        for doc in reversed(prior_docs):
            st = next((m["status"] for m in doc.get("metrics") or [] if m.get("metric_id") == t["metric_id"]), None)
            same = (doc.get("metric_definition_hashes") or {}).get(t["metric_id"]) == hashes.get(t["metric_id"])
            if doc.get("validity") == "VALID" and same and st == want:
                n += 1
            else:
                break
        if n >= t["consecutive_cycles"]:
            return "PIVOT", f"{t['id']} 충족: {t['metric_id']} {want} {n}사이클 연속(비교 가능한 유효 사이클)", t["pivot_id"]
        A.issue("TRIGGER_NOT_MET", "INFO", f"{t['id']}: {t['metric_id']} {want} {n}/{t['consecutive_cycles']}사이클")
    return "HOLD", ("실패했지만 사전 트리거 미충족 — 재실험" if want == "FAIL" else "회색 지대 — 설계 변경 후 재실험"), None


def result(A, digest, plan, counts, inputs, ev, validity, rows):
    return {
        "schema_version": bc.SCHEMA_VERSION,
        "experiment_id": plan["experiment"]["id"] if plan else None,
        "plan_revision": plan["plan_revision"] if plan else None,
        "lock_sha256": digest,
        "input_hashes": inputs,
        "freeze_evidence": ev,
        "validity": validity,
        "counts": counts,
        "metrics": rows or [],
        "combined_status": "INVALID",
        "issues": A.issues,
        "excluded": A.excluded,
        "proposal": "HOLD" if validity != "SIMULATED" else "SIMULATED",
        "proposal_reason": "사전 기준 또는 자료 무결성 미확인",
        "pivot_id": None,
        "simulated": None,
        "evidence_refs": [],
        "decision_final": False,
        "note": "분석은 제안이다. 정성 검토와 사람 승인(check_decision.py) 전에는 확정되지 않는다.",
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cycle_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--prd")
    ap.add_argument("--prior", nargs="*", default=[])
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    cycle, out = Path(a.cycle_dir), Path(a.out)
    if not cycle.is_dir() or (a.prd and not Path(a.prd).is_dir()):
        print(f"ERROR 경로 없음: {cycle} / {a.prd}")
        return 2
    if out.exists():
        print(f"ERROR {out} 가 이미 있음 — 과거 분석은 덮어쓰지 않는다")
        return 2
    doc, code = analyze(cycle, Path(a.prd) if a.prd else None, [Path(x) for x in a.prior])
    out.write_bytes(bc.canonical_bytes(doc))
    print(f"validity={doc['validity']} combined={doc['combined_status']} proposal={doc['proposal']} decision_final=false")
    for i in doc["issues"]:
        print(f"{i['severity']:<7} [{i['code']}] {i['detail']}")
    for m in doc["metrics"]:
        print(f"metric {m['metric_id']}: value={m['value']} {m['unit']} n_participants={m['n_participants']} n_observations={m['n_observations']} status={m['status']} {m['reason']}")
    print(f"analysis → {out} (exit {code})")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
