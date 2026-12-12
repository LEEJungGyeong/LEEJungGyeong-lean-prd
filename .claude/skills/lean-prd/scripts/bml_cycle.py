"""bml_cycle.py — 실험 기준 동결·분석·결정 확인 공통 라이브러리 (V1, I2).

계약: design/architecture/07_DATA_CONTRACT.md §4·§7·§8, 11_IMPLEMENTATION_CLARIFICATIONS.md AR03~AR06.
표준 라이브러리만 사용한다. 계산식 문자열을 eval/exec 하지 않는다.
해시와 git commit은 수정 탐지·시간 순서의 자료일 뿐, 사전 등록이나 자료 진위의 독립 증명이 아니다.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

SCHEMA_VERSION = "1.0"
UNIT_FROM_MD = {"%": "percent", "": "ratio", "분": "minutes", "초": "seconds", "시간": "hours",
                "명": "count", "건": "count", "회": "count", "점": "score", "원": "krw", "일": "days"}
UNITS = set(UNIT_FROM_MD.values())
OBS_UNITS = {"participant", "review", "item", "session"}
AGGREGATIONS = {"proportion", "mean", "count"}
WEIGHTINGS = {"per_observation", "per_participant"}
PAIRS = {("gte", "lt"), ("lte", "gt")}
H_STATUS = {"active", "validated", "rejected", "retired", "on_hold"}
AI_ROLE_RE = re.compile(r"\b(ai|claude|assistant|gpt|llm|bot|agent)\b|자동|에이전트", re.I)


# 근거 참조 형식 (I2.1 IR06). file:은 저장소 루트 기준 상대 경로로 존재를 기계 확인한다.
# url:/issue:는 외부 근거이며 형식만 확인하고, 내용 확인은 사람이 한다.
REF_RE = re.compile(r"^(file):(?!/)(?!.*\.\.)(\S.*)$|^(url):(https://\S+)$|^(issue):([\w.-]+/[\w.-]+#\d+)$")


def ref_kind(ref) -> tuple[str | None, str]:
    m = REF_RE.match(ref) if isinstance(ref, str) else None
    if not m:
        return None, ""
    g = [x for x in m.groups() if x is not None]
    return g[0], g[1]


def real_date(value, where: str) -> date:
    """YYYY-MM-DD 이고 실제로 존재하는 날짜 (IR04)."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ContractError(f"{where}: YYYY-MM-DD → {value!r}")
    try:
        return date.fromisoformat(value)
    except ValueError as e:
        raise ContractError(f"{where}: 존재하지 않는 날짜 → {value!r}") from e


def unique_ids(items, where: str) -> list:
    """객체 배열의 id를 사전에 넣기 전에 중복 검사 (IR01)."""
    if not isinstance(items, list):
        raise ContractError(f"{where}: 배열이어야 함")
    ids = [text(x.get("id") if isinstance(x, dict) else None, f"{where}[].id") for x in items]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise ContractError(f"{where}: id 중복 {dup}")
    return ids


class ContractError(Exception):
    """계약·구조 오류 (exit 1)."""


# ---------------------------------------------------------------------------
# JSON / 해시
# ---------------------------------------------------------------------------

def _no_dup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ContractError(f"JSON 키 중복: {k}")
        d[k] = v
    return d


def _no_float(s):
    raise ContractError(f"소수는 JSON 문자열로 저장해야 함(부동소수 금지): {s}")


def _no_const(s):
    raise ContractError(f"NaN/Infinity 금지: {s}")


def load_json_bytes(b: bytes):
    try:
        text = b.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ContractError(f"UTF-8 아님: {e}") from e
    try:
        return json.loads(text, object_pairs_hook=_no_dup, parse_float=_no_float, parse_constant=_no_const)
    except json.JSONDecodeError as e:
        raise ContractError(f"JSON 형식 오류: {e}") from e


def load_json(path: Path):
    return load_json_bytes(Path(path).read_bytes())


def canonical_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


# ---------------------------------------------------------------------------
# 값 파서
# ---------------------------------------------------------------------------

def dec(value, where: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, str):
        raise ContractError(f"{where}: 소수는 문자열이어야 함 → {value!r}")
    try:
        d = Decimal(value)
    except InvalidOperation as e:
        raise ContractError(f"{where}: 숫자 아님 → {value!r}") from e
    if not d.is_finite():
        raise ContractError(f"{where}: 유한한 수가 아님 → {value!r}")
    return d


def integer(value, where: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ContractError(f"{where}: 정수여야 함 → {value!r}")
    if value < minimum:
        raise ContractError(f"{where}: {minimum} 이상이어야 함 → {value}")
    return value


def text(value, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{where}: 비어 있지 않은 문자열이어야 함 → {value!r}")
    return value


def str_list(value, where: str, allow_empty: bool = False) -> list:
    if not isinstance(value, list) or not all(isinstance(x, str) and x for x in value):
        raise ContractError(f"{where}: 문자열 배열이어야 함 → {value!r}")
    if not allow_empty and not value:
        raise ContractError(f"{where}: 비어 있으면 안 됨")
    if len(set(value)) != len(value):
        raise ContractError(f"{where}: 중복 항목")
    return value


def parse_time(value: str, where: str) -> datetime:
    try:
        t = datetime.fromisoformat(value)
    except (TypeError, ValueError) as e:
        raise ContractError(f"{where}: ISO8601 시각이 아님 → {value!r}") from e
    if t.tzinfo is None:
        raise ContractError(f"{where}: 시간대(예 +09:00)가 없음 → {value!r}")
    return t


# ---------------------------------------------------------------------------
# 계획(동결 대상) 검증
# ---------------------------------------------------------------------------

def validate_plan(plan: dict) -> dict:
    """동결 전/분석 전 계획 계약 검사. 문제가 있으면 ContractError."""
    if not isinstance(plan, dict):
        raise ContractError("최상위는 객체여야 함")
    if plan.get("schema_version") != SCHEMA_VERSION:
        raise ContractError(f"schema_version은 '{SCHEMA_VERSION}' → {plan.get('schema_version')!r}")
    integer(plan.get("plan_revision"), "plan_revision", 1)
    prod = plan.get("product") or {}
    text(prod.get("name"), "product.name"), text(prod.get("version"), "product.version")

    segs = plan.get("segments")
    if not isinstance(segs, list) or not segs:
        raise ContractError("segments: 1개 이상 필요")
    seg_ids = unique_ids(segs, "segments")

    hyps = plan.get("hypotheses")
    if not isinstance(hyps, list) or not hyps:
        raise ContractError("hypotheses: 1개 이상 필요")
    unique_ids(hyps, "hypotheses")
    unique_ids(plan.get("metrics") or [], "metrics")
    unique_ids(plan.get("triggers") or [], "triggers")
    unique_ids(plan.get("kill_rules") or [], "kill_rules")
    h_status = {}
    for h in hyps:
        hid = text(h.get("id"), "hypotheses[].id")
        if h.get("status") not in H_STATUS:
            raise ContractError(f"{hid}.status는 {sorted(H_STATUS)} 중 하나 → {h.get('status')!r}")
        text(h.get("statement"), f"{hid}.statement")
        h_status[hid] = h["status"]
    str_list(list(h_status), "hypotheses[].id")

    metrics = {}
    for m in plan.get("metrics") or []:
        mid = text(m.get("id"), "metrics[].id")
        if mid in metrics:
            raise ContractError(f"metrics: {mid} 중복")
        metrics[mid] = m
        if m.get("mode") not in ("decision", "observe_only"):
            raise ContractError(f"{mid}.mode는 decision/observe_only → {m.get('mode')!r}")
        str_list(m.get("hypothesis_ids"), f"{mid}.hypothesis_ids", allow_empty=m["mode"] == "observe_only")
        if m.get("unit") not in UNITS:
            raise ContractError(f"{mid}.unit은 {sorted(UNITS)} 중 하나 → {m.get('unit')!r}")
        ou = m.get("observation_unit")
        if ou not in OBS_UNITS and not (isinstance(ou, str) and ou.startswith("custom:")):
            raise ContractError(f"{mid}.observation_unit → {ou!r}")
        agg = m.get("aggregation")
        if agg not in AGGREGATIONS:
            raise ContractError(f"{mid}.aggregation은 proportion/mean/count (그 외는 manual_verified로 사람 계산) → {agg!r}")
        if agg in ("proportion", "mean") and m.get("weighting") not in WEIGHTINGS:
            raise ContractError(f"{mid}.weighting은 per_observation/per_participant → {m.get('weighting')!r}")
        if agg == "proportion" and m["unit"] not in ("percent", "ratio"):
            raise ContractError(f"{mid}: proportion의 unit은 percent 또는 ratio")
        if agg == "count":
            if m["unit"] != "count" or m.get("count_key") not in ("participant", "observation"):
                raise ContractError(f"{mid}: count는 unit=count, count_key=participant/observation")
        vr = m.get("valid_range") or {}
        lo, hi = dec(vr.get("min"), f"{mid}.valid_range.min"), dec(vr.get("max"), f"{mid}.valid_range.max")
        if lo >= hi:
            raise ContractError(f"{mid}.valid_range: min ≥ max")
        if agg == "mean":
            orng = m.get("observation_range") or {}
            if dec(orng.get("min"), f"{mid}.observation_range.min") >= dec(orng.get("max"), f"{mid}.observation_range.max"):
                raise ContractError(f"{mid}.observation_range: min ≥ max")
        if m.get("missing_policy") not in ("hold", "exclude"):
            raise ContractError(f"{mid}.missing_policy는 hold/exclude")
        if m.get("duplicate_policy") != "hold":
            raise ContractError(f"{mid}.duplicate_policy는 V1에서 hold만 지원")
        if m["mode"] == "decision":
            ps, fl = m.get("pass") or {}, m.get("fail") or {}
            if (ps.get("op"), fl.get("op")) not in PAIRS:
                raise ContractError(f"{mid}: (pass.op, fail.op)는 (gte,lt) 또는 (lte,gt) → ({ps.get('op')}, {fl.get('op')})")
            pv, fv = dec(ps.get("value"), f"{mid}.pass.value"), dec(fl.get("value"), f"{mid}.fail.value")
            if ps["op"] == "gte" and pv < fv or ps["op"] == "lte" and pv > fv:
                raise ContractError(f"{mid}: 통과·실패 경계가 겹침")
            if not (lo <= pv <= hi and lo <= fv <= hi):
                raise ContractError(f"{mid}: 경계가 valid_range 밖")
            for h in m["hypothesis_ids"]:
                if h not in h_status:
                    raise ContractError(f"{mid}: 정의되지 않은 가설 {h}")

    e = plan.get("experiment") or {}
    eid = text(e.get("id"), "experiment.id")
    for h in str_list(e.get("hypothesis_ids"), "experiment.hypothesis_ids"):
        if h_status.get(h) != "active":
            raise ContractError(f"{eid}: 활성 가설만 실험 대상 → {h} 상태 {h_status.get(h)!r}")
    mids = str_list(e.get("metric_ids"), "experiment.metric_ids")
    for mid in mids:
        if mid not in metrics:
            raise ContractError(f"{eid}: 정의되지 않은 지표 {mid}")
    decision = [m for m in mids if metrics[m]["mode"] == "decision"]
    if not decision:
        raise ContractError(f"{eid}: 판정(decision) 지표가 없음")
    # IR05: 판정 지표의 가설과 실험 가설의 연결
    for mid in decision:
        if not set(metrics[mid]["hypothesis_ids"]) & set(e["hypothesis_ids"]):
            raise ContractError(f"{eid}: 판정 지표 {mid}의 가설 {metrics[mid]['hypothesis_ids']}가 실험 가설 {e['hypothesis_ids']}와 연결되지 않음")
    for h in e["hypothesis_ids"]:
        if not any(h in metrics[m]["hypothesis_ids"] for m in decision):
            raise ContractError(f"{eid}: 실험 가설 {h}를 판정하는 지표가 없음")
    text(e.get("milestone_id"), "experiment.milestone_id")
    for s in str_list(e.get("target_segment_ids"), "experiment.target_segment_ids"):
        if s not in seg_ids:
            raise ContractError(f"{eid}: 정의되지 않은 세그먼트 {s}")
    integer(e.get("min_participants"), "experiment.min_participants", 1)
    mo = e.get("min_observations_by_metric")
    if not isinstance(mo, dict) or set(mo) != set(decision):
        raise ContractError(f"{eid}.min_observations_by_metric: 판정 지표 {decision}와 정확히 같은 키 필요 → {mo!r}")
    for k, v in mo.items():
        integer(v, f"min_observations_by_metric.{k}", 1)
    w = e.get("observation_window") or {}
    st, en = parse_time(w.get("start_at"), "observation_window.start_at"), parse_time(w.get("end_at"), "observation_window.end_at")
    if st >= en:
        raise ContractError("observation_window: start_at < end_at 이어야 함")
    if e.get("out_of_window_policy") not in ("hold", "exclude"):
        raise ContractError("experiment.out_of_window_policy는 hold/exclude")
    el = e.get("eligibility") or {}
    for k in ("require_consent", "require_completed"):
        if not isinstance(el.get(k), bool):
            raise ContractError(f"experiment.eligibility.{k}: true/false")
    c = e.get("combination") or {}
    kind = c.get("kind")
    pri = str_list(c.get("primary_metric_ids", None), "combination.primary_metric_ids", allow_empty=True)
    gua = str_list(c.get("guardrail_metric_ids", None), "combination.guardrail_metric_ids", allow_empty=True)
    if kind in ("all", "any"):
        if pri or gua:
            raise ContractError(f"combination {kind}: primary/guardrail 목록은 빈 배열")
    elif kind == "primary_guardrails":
        if len(pri) != 1 or not gua or set(pri) & set(gua) or set(pri) | set(gua) != set(decision):
            raise ContractError(f"combination primary_guardrails: 주지표 1개 + 가드레일 ≥1이 판정 지표 {decision}를 중복 없이 정확히 구성해야 함")
    else:
        raise ContractError(f"combination.kind는 all/any/primary_guardrails → {kind!r}")

    for t in plan.get("triggers") or []:
        tid = text(t.get("id"), "triggers[].id")
        if t.get("metric_id") not in decision:
            raise ContractError(f"{tid}: 이 실험의 판정 지표가 아님 → {t.get('metric_id')}")
        if t.get("condition") not in ("fail", "grey"):
            raise ContractError(f"{tid}.condition은 fail/grey")
        integer(t.get("consecutive_cycles"), f"{tid}.consecutive_cycles", 1)
        text(t.get("pivot_id"), f"{tid}.pivot_id")
    for k in plan.get("kill_rules") or []:
        if k.get("manual_review_required") is not True:
            raise ContractError(f"{k.get('id')}: Kill 규칙은 manual_review_required=true (자동 Kill 금지)")

    ap = plan.get("approval") or {}
    role = text(ap.get("approved_by_role"), "approval.approved_by_role")
    if AI_ROLE_RE.search(role):
        raise ContractError(f"approval.approved_by_role: AI는 승인자가 될 수 없음 → {role!r}")
    if ref_kind(text(ap.get("approval_ref"), "approval.approval_ref"))[0] is None:
        raise ContractError(f"approval.approval_ref: file:<저장소 상대 경로> / url:https://… / issue:<owner/repo>#<번호> 중 하나 → {ap.get('approval_ref')!r}")
    real_date(ap.get("approved_at"), "approval.approved_at")
    return {"metrics": metrics, "decision": decision, "h_status": h_status, "window": (st, en)}


def metric_def_hash(metric: dict) -> str:
    return sha256_bytes(canonical_bytes(metric))


# ---------------------------------------------------------------------------
# 판정
# ---------------------------------------------------------------------------

def classify(value: Fraction, metric: dict) -> str:
    """반올림 전 정확한 값으로 PASS/FAIL/GREY. (gte,lt) 높을수록, (lte,gt) 낮을수록 좋음."""
    p, f = metric["pass"], metric["fail"]
    pv, fv = Fraction(Decimal(p["value"])), Fraction(Decimal(f["value"]))
    if p["op"] == "gte":
        if value >= pv:
            return "PASS"
        if value < fv:
            return "FAIL"
    else:
        if value <= pv:
            return "PASS"
        if value > fv:
            return "FAIL"
    return "GREY"


def combine(statuses: dict, combination: dict) -> str:
    """07 §4 결합 규칙. 판정 지표 하나라도 INVALID이면 결합 전에 INVALID."""
    if any(s == "INVALID" for s in statuses.values()):
        return "INVALID"
    kind = combination["kind"]
    vals = list(statuses.values())
    if kind == "all":
        return "FAIL" if "FAIL" in vals else "PASS" if all(v == "PASS" for v in vals) else "GREY"
    if kind == "any":
        return "PASS" if "PASS" in vals else "FAIL" if all(v == "FAIL" for v in vals) else "GREY"
    group = combination["primary_metric_ids"] + combination["guardrail_metric_ids"]
    gv = [statuses[m] for m in group]
    return "FAIL" if "FAIL" in gv else "PASS" if all(v == "PASS" for v in gv) else "GREY"


def frac_str(v: Fraction, places: int = 4) -> str:
    q = Decimal(v.numerator) / Decimal(v.denominator)
    return str(q.quantize(Decimal(1).scaleb(-places)))


# ---------------------------------------------------------------------------
# git 동결 증거
# ---------------------------------------------------------------------------

def git(args: list[str], cwd: Path):
    try:
        p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return p


def freeze_evidence(cycle_dir: Path, data_files: list[Path]) -> tuple[dict, list[dict]]:
    """lock이 자료보다 먼저 커밋되고 그 뒤 바뀌지 않았는지. (evidence, issues)."""
    issues: list[dict] = []
    ev = {"lock_commit": None, "data_commits": {}, "lock_changed_after_freeze": False}
    top = git(["rev-parse", "--show-toplevel"], cycle_dir)
    if top is None or top.returncode != 0:
        issues.append({"code": "NO_FREEZE_EVIDENCE", "severity": "HOLD", "detail": "git 저장소가 아니어서 실험 전 동결 커밋을 확인할 수 없음"})
        return ev, issues
    root = Path(top.stdout.strip())
    lock = (cycle_dir / "plan.lock.json").resolve().relative_to(root.resolve()).as_posix()
    added = git(["log", "--diff-filter=A", "--format=%H", "--", lock], root)
    commits = [c for c in (added.stdout.split() if added and added.returncode == 0 else [])]
    if not commits:
        issues.append({"code": "NO_FREEZE_EVIDENCE", "severity": "HOLD", "detail": "plan.lock.json이 커밋되지 않음 — 자료 수집 전 동결 커밋 필요"})
        return ev, issues
    lock_commit = commits[-1]
    ev["lock_commit"] = lock_commit
    touched = git(["log", "--format=%H", "--", lock], root)
    n_touch = len(touched.stdout.split()) if touched and touched.returncode == 0 else 0
    dirty = git(["diff", "--quiet", "HEAD", "--", lock], root)
    if n_touch > 1 or (dirty is not None and dirty.returncode != 0):
        ev["lock_changed_after_freeze"] = True
        issues.append({"code": "LOCK_CHANGED_AFTER_FREEZE", "severity": "INVALID", "detail": "동결 커밋 이후 plan.lock.json이 변경됨 — 결과를 본 뒤 기준 변경 의심. 재실험은 새 cycle/lock"})
    for f in data_files:
        rel = f.resolve().relative_to(root.resolve()).as_posix()
        a = git(["log", "--diff-filter=A", "--format=%H", "--", rel], root)
        cs = a.stdout.split() if a and a.returncode == 0 else []
        if not cs:
            ev["data_commits"][f.name] = None
            continue
        first = cs[-1]
        ev["data_commits"][f.name] = first
        anc = git(["merge-base", "--is-ancestor", lock_commit, first], root)
        if first == lock_commit or anc is None or anc.returncode != 0:
            issues.append({"code": "DATA_NOT_AFTER_FREEZE", "severity": "HOLD", "detail": f"{f.name}가 동결 커밋 이후가 아니라 같은 커밋 또는 그 전에 추가됨"})
    return ev, issues
