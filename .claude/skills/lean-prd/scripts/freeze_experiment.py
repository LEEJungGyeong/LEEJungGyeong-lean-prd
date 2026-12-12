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
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bml_cycle as bc  # noqa: E402
import prd_rules  # noqa: E402

AGG_RE = r"\b(proportion|mean|count)\b"


SEG_RE = r"(?<![A-Za-z0-9_])C\d+(?!\d)"
PRD_CHANGE = " — 기준을 바꾸려면 PRD를 변경 보호 절차로 개정·승인한 뒤 plan_revision을 올려 다시 동결"


def _clauses(text: str) -> list[str]:
    return [c.strip() for c in re.split(r"[,;，]", text or "") if c.strip()]


def _policy(clauses: list[str], word: str) -> str | None:
    """'결측은 보류' → hold, '… 제외' → exclude, 그 외 문구 → 'other', 언급 없음 → None."""
    hit = [c for c in clauses if word in c]
    if not hit:
        return None
    pol = {("hold" if "보류" in c else "exclude" if "제외" in c else "other") for c in hit}
    return pol.pop() if len(pol) == 1 else "other"


def crosscheck_prd(plan: dict, info: dict, prd_dir: Path, checks: list[str] | None = None) -> list[str]:
    """plan이 Markdown PRD(V1 기획 원본)의 기준을 그대로 옮겼는지 대조. 불일치는 errs, 기계 비교 불가는 checks(사람 확인)."""
    errs: list[str] = []
    checks = checks if checks is not None else []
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
    _crosscheck_more(plan, info, p, kv, errs, checks)
    return errs


def _crosscheck_more(plan, info, p, kv, errs, checks) -> None:
    """I2.1 IR02·IR03·IR05·IR08~IR11: 결합 ID, 적격 조건, 가설 연결, 트리거·Pivot, 마일스톤, 기간, 결측·중복·범위 정책."""
    e, eid, metrics, decision = plan["experiment"], plan["experiment"]["id"], info["metrics"], info["decision"]
    if kv:
        # IR02 결합 규칙의 정확한 ID
        comb = kv.get("결합 규칙", "")
        if e["combination"]["kind"] == "primary_guardrails":
            pri = re.findall(r"주지표\s*(M\d+)", comb)
            gua = re.findall(r"M\d+", comb.split("가드레일", 1)[1]) if "가드레일" in comb else []
            if pri != e["combination"]["primary_metric_ids"] or sorted(gua) != sorted(e["combination"]["guardrail_metric_ids"]):
                errs.append(f"결합 규칙 ID: plan 주지표 {e['combination']['primary_metric_ids']}·가드레일 {e['combination']['guardrail_metric_ids']} ≠ PRD 06 {eid} 주지표 {pri}·가드레일 {gua}")
        # IR03 적격·동의·완료 조건
        el = kv.get("적격 조건", "")
        want = {"require_consent": re.search(r"동의\s*(필수|불필요)", el), "require_completed": re.search(r"완료\s*(필수|불필요)", el)}
        if not all(want.values()):
            errs.append(f"PRD 06 {eid}: '- 적격 조건: 동의 필수|불필요, 완료 필수|불필요' 줄이 없거나 읽을 수 없음 → plan eligibility를 대조할 근거 없음")
        else:
            for k, m in want.items():
                if (m.group(1) == "필수") != e["eligibility"][k]:
                    errs.append(f"적격 조건 {k}: plan {e['eligibility'][k]} ≠ PRD 06 {eid} '{el}'")
        # IR11 기간 밖 자료 처리
        inval = kv.get("무효 조건", "")
        if "기간 밖" in inval:
            pol = "hold" if re.search(r"기간 밖[^→]*→\s*보류", inval) or ("보류" in inval and "제외" not in inval) else "exclude" if "제외" in inval else None
            if pol and pol != e["out_of_window_policy"]:
                errs.append(f"기간 밖 자료: plan out_of_window_policy {e['out_of_window_policy']} ≠ PRD 06 {eid} 무효 조건 '{inval}'")
            elif pol is None:
                checks.append(f"PRD 06 {eid} 무효 조건의 기간 밖 처리 문구를 기계 해석 불가 → plan {e['out_of_window_policy']}를 사람이 확인")
        else:
            checks.append(f"PRD 06 {eid} 무효 조건에 기간 밖 자료 처리가 없음 → plan out_of_window_policy {e['out_of_window_policy']}를 사람이 확인")
    # 06 §1 실험 → 가설·마일스톤 (09 연결)
    prio = next((r for r in p.e_prio if r[0] == eid), None)
    if prio is None or len(prio) < 4:
        errs.append(f"PRD 06 §1: {eid} 우선순위 행 없음")
    else:
        if set(prd_rules.ids("H", prio[1])) != set(e["hypothesis_ids"]):
            errs.append(f"실험 가설: plan {e['hypothesis_ids']} ≠ PRD 06 §1 {eid} '{prio[1]}'")
        if prd_rules.clean(prio[3]) != e["milestone_id"]:
            errs.append(f"마일스톤: plan {e['milestone_id']} ≠ PRD 06 §1 {eid} '{prio[3]}'")
    ms = next((b for b in p.ms_blocks if b[0] == e["milestone_id"]), None)
    if ms is None:
        errs.append(f"PRD 09 §2: {e['milestone_id']} 상세 블록 없음")
    else:
        mkv = prd_rules.kv_lines(ms[2])
        if not set(e["hypothesis_ids"]) <= set(prd_rules.ids("H", mkv.get("검증 가설", ""))):
            errs.append(f"PRD 09 {e['milestone_id']} 검증 가설 '{mkv.get('검증 가설')}'에 실험 가설 {e['hypothesis_ids']}가 없음")
        hits = [(mid, t) for mid, t, _l in prd_rules.metric_mentions(mkv.get("종료 조건", "")) if mid in decision]
        if not hits:
            errs.append(f"PRD 09 {e['milestone_id']} 종료 조건 '{mkv.get('종료 조건')}'에 이 실험의 판정 지표 기준이 없음")
        for mid, t in hits:
            want = (metrics[mid]["pass"]["op"], bc.dec(metrics[mid]["pass"]["value"], mid))
            if (t[0], t[1]) != want:
                errs.append(f"PRD 09 {e['milestone_id']} 종료 조건 {mid} {prd_rules.fmt(t)} ≠ plan 통과 {want[0]} {want[1]}")
    # IR05 지표 ↔ 가설 (05 표 8열)
    for mid in decision:
        row = next((r for r in p.m_rows if r[0] == mid), None)
        if row and len(row) >= 8 and set(prd_rules.ids("H", row[7])) != set(metrics[mid]["hypothesis_ids"]):
            errs.append(f"{mid} 검증 가설: plan {metrics[mid]['hypothesis_ids']} ≠ PRD 05 §2 '{row[7]}'")
    # IR08·IR09 트리거와 Pivot
    p_ids = {r[0] for r in p.p_rows}
    prd_trig = {}
    for row in p.t_rows:
        tr = prd_rules.parse_trigger(row[1] if len(row) > 1 else "")
        if tr.get("metric") in decision:
            tr["pivot"] = prd_rules.ids("P", row[2]) if len(row) > 2 else []
            prd_trig[row[0]] = tr
    plan_trig = {t["id"]: t for t in plan.get("triggers") or []}
    for tid in sorted(set(prd_trig) - set(plan_trig)):
        errs.append(f"트리거 {tid}: PRD 10 §2에 있으나 plan에 없음")
    for tid, t in plan_trig.items():
        if t["pivot_id"] not in p_ids:
            errs.append(f"트리거 {tid}: pivot_id {t['pivot_id']}가 PRD 10 §3에 정의되지 않음")
        tr = prd_trig.get(tid)
        if tr is None:
            errs.append(f"트리거 {tid}: plan에 있으나 PRD 10 §2에 이 실험 지표의 같은 ID 트리거가 없음")
            continue
        fl = metrics[t["metric_id"]]["fail"]
        cond = "grey" if tr["grey"] else "fail"
        if tr.get("metric") != t["metric_id"] or cond != t["condition"]:
            errs.append(f"트리거 {tid}: plan {t['metric_id']} {t['condition']} ≠ PRD 10 §2 {tr.get('metric')} {cond}")
        if cond == "fail" and (tr.get("op"), tr.get("value")) != (fl["op"], bc.dec(fl["value"], tid)):
            errs.append(f"트리거 {tid}: PRD 10 §2 조건 {tr.get('op')} {tr.get('value')} ≠ plan 실패 경계 {fl['op']} {fl['value']}")
        if tr.get("consecutive") != t["consecutive_cycles"]:
            errs.append(f"트리거 {tid}: 연속 횟수 plan {t['consecutive_cycles']} ≠ PRD 10 §2 {tr.get('consecutive')}")
        if tr["pivot"] != [t["pivot_id"]]:
            errs.append(f"트리거 {tid}: 연결 옵션 plan {t['pivot_id']} ≠ PRD 10 §2 {tr['pivot']}")
    # IR10 관찰 기간 = 06 §4 시작·종료 (시작 포함, 종료일 00:00 제외)
    sch = next((r for r in p.schedule if r[0] == eid), None)
    st, en = info["window"]
    if sch is None:
        errs.append(f"PRD 06 §4: {eid} 일정 행 없음 → 관찰 기간을 대조할 근거 없음")
    else:
        got = (st.date().isoformat(), en.date().isoformat())
        if got != (prd_rules.clean(sch[1]), prd_rules.clean(sch[2])) or st.timetz().replace(tzinfo=None).isoformat() != "00:00:00" or en.timetz().replace(tzinfo=None).isoformat() != "00:00:00":
            errs.append(f"관찰 기간: plan {e['observation_window']['start_at']}~{e['observation_window']['end_at']} ≠ PRD 06 §4 {eid} {sch[1]}~{sch[2]}(각 날짜 00:00, 종료 제외)")
    # IR11 지표별 허용 범위·결측·중복
    for mid in decision:
        m, c = metrics[mid], p.contracts.get(mid)
        if c is None:
            continue
        rng = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*~\s*(-?\d+(?:\.\d+)?)\s*\S*\s*", prd_rules.clean(c.get("허용값 범위", "")))
        vr = (bc.dec(m["valid_range"]["min"], mid), bc.dec(m["valid_range"]["max"], mid))
        if not rng:
            checks.append(f"{mid} 허용값 범위 '{c.get('허용값 범위')}' 기계 해석 불가 → plan valid_range {vr[0]}~{vr[1]}을 사람이 확인")
        elif (bc.dec(rng.group(1), mid), bc.dec(rng.group(2), mid)) != vr:
            errs.append(f"{mid} 허용값 범위: plan {vr[0]}~{vr[1]} ≠ PRD 05 계약 '{c.get('허용값 범위')}'")
        elif m["aggregation"] == "mean" and (bc.dec(m["observation_range"]["min"], mid), bc.dec(m["observation_range"]["max"], mid)) != vr:
            checks.append(f"{mid} 관찰값 범위 {m['observation_range']}는 PRD에 별도 항목이 없음 → 사람이 확인")
        cl = _clauses(c.get("중복·결측 처리", ""))
        miss, dup = _policy(cl, "결측"), _policy(cl, "중복")
        if miss is None:
            checks.append(f"{mid} 중복·결측 처리 '{c.get('중복·결측 처리')}'에 결측 규칙이 없음 → plan missing_policy {m['missing_policy']}를 사람이 확인")
        elif miss == "other":
            errs.append(f"{mid} 결측 처리: PRD '{c.get('중복·결측 처리')}'는 V1 plan의 hold/exclude로 옮길 수 없음(plan {m['missing_policy']})")
        elif miss != m["missing_policy"]:
            errs.append(f"{mid} 결측 처리: plan {m['missing_policy']} ≠ PRD 05 계약 '{c.get('중복·결측 처리')}'")
        if dup is None:
            checks.append(f"{mid} 중복·결측 처리에 중복 규칙이 없음 → plan duplicate_policy {m['duplicate_policy']}를 사람이 확인")
        elif dup != m["duplicate_policy"]:
            errs.append(f"{mid} 중복 처리: plan {m['duplicate_policy']} ≠ PRD 05 계약 '{c.get('중복·결측 처리')}'(V1은 보류만 지원)")


def _repo_root(path: Path) -> Path:
    top = bc.git(["rev-parse", "--show-toplevel"], path)
    return Path(top.stdout.strip()) if top is not None and top.returncode == 0 else Path.cwd()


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
    checks: list[str] = []
    errs = crosscheck_prd(plan, info, prd, checks)
    root = _repo_root(out)
    ap_kind, ap_val = bc.ref_kind(plan["approval"]["approval_ref"])
    if ap_kind == "file" and not (root / ap_val).is_file():
        print(f"FAIL [PLAN_CONTRACT] approval.approval_ref 파일 없음: {ap_val} (저장소 루트 기준) — 사전 승인 근거를 먼저 남길 것")
        return 1
    if ap_kind in ("url", "issue"):
        checks.append(f"사전 승인 근거가 외부 참조({plan['approval']['approval_ref']}) — 내용은 사람이 확인")
    if errs:
        for x in errs:
            print(f"FAIL [PRD_MISMATCH] {x}")
        print(f"\n결과: 동결 거부 — PRD와 계획 불일치 {len(errs)}건{PRD_CHANGE}")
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
        "human_checks": checks,
    }
    b = bc.canonical_bytes(lock)
    digest = bc.sha256_bytes(b)
    lock_path.write_bytes(b)
    sha_path.write_text(f"{digest}  plan.lock.json\n", encoding="utf-8")
    print(f"ok   [FREEZE] {lock_path} 작성 (sha256 {digest})")
    for c in checks:
        print(f"CHECK [HUMAN_REVIEW] {c}")
    if lock["protocol_sha256"] is None:
        print("WARN [FREEZE] protocol.md 없음 — 사람이 읽는 실험 프로토콜을 함께 남길 것")
    print("다음: 자료 수집 전에 plan.lock.json·plan.lock.sha256을 git commit 하세요(사용자 지시로). 커밋이 없으면 분석은 HOLD.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
