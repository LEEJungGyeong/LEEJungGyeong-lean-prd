"""casekit.py — I2 결정론 시험 실행기 (unittest와 결과 보고서가 공유).

모든 사례는 임시 디렉터리에서 정상 fixture를 복제해 실행한다. 저장소의 docs/prd, experiments/ 는 읽거나 바꾸지 않는다.
CLI는 subprocess로 실제 실행하여 실제 종료 코드를 확인한다.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".claude/skills/lean-prd/scripts"
FIX = ROOT / "tests/fixtures"
PRD_VALID = FIX / "prd_valid"
PY = sys.executable
P_HEAD = "participant_id,segment_id,is_virtual,eligible,eligibility_reason,consent_recorded,completed"
O_HEAD = "participant_id,metric_id,observation_id,value,observed_at,is_virtual"
GIT_ID = ["-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false"]


def load(name: str) -> dict:
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def run(args: list, cwd: Path | None = None) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", *map(str, args)], cwd=cwd, capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout + p.stderr


def git(args: list, cwd: Path) -> None:
    subprocess.run(["git", *GIT_ID, *args], cwd=cwd, check=True, capture_output=True, text=True)


def apply_edits(d: Path, edits: list) -> None:
    for e in edits:
        f = d / e["file"]
        t = f.read_text(encoding="utf-8")
        n = t.count(e["old"])
        if n != 1:
            raise AssertionError(f"fixture 조작 문자열이 {n}회 발견(정확히 1회여야 함): {e['file']} / {e['old'][:50]!r}")
        f.write_text(t.replace(e["old"], e["new"]), encoding="utf-8")


def fail_tags(out: str) -> list[str]:
    tags = []
    for line in out.splitlines():
        m = re.match(r"^FAIL\s+\[([^\]\s]+)", line)
        if m:
            tags.append(m.group(1))
    return sorted(set(tags))


# ---------------------------------------------------------------------------
# validator
# ---------------------------------------------------------------------------

def run_mutation(case: dict, history: bool = False) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        prd = Path(tmp) / "prd"
        shutil.copytree(PRD_VALID, prd)
        extra = []
        if history:
            base = Path(tmp) / "base"
            shutil.copytree(PRD_VALID, base)
            apply_edits(base, case.get("base_edits", []))
            extra = ["--base", base]
        apply_edits(prd, case.get("edits", []))
        if case.get("delete"):
            (prd / case["delete"]).unlink()
        code, out = run([SCRIPTS / "validate_prd.py", prd, *extra])
    return {"exit": code, "tags": fail_tags(out), "out": out}


# ---------------------------------------------------------------------------
# cycle (freeze / analyze / decision)
# ---------------------------------------------------------------------------

def set_path(obj, path: str, value) -> None:
    keys = path.split(".")
    for k in keys[:-1]:
        obj = obj[int(k)] if isinstance(obj, list) else obj[k]
    last = keys[-1]
    if isinstance(obj, list):
        obj[int(last)] = value
    else:
        obj[last] = value


def plan_text(plan: str, patch: dict | None = None, raw_replace: list | None = None) -> str:
    obj = json.loads((FIX / f"cycle/plan_{plan}.json").read_text(encoding="utf-8"))
    for k, v in (patch or {}).items():
        set_path(obj, k, v)
    text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    if raw_replace:
        assert text.count(raw_replace[0]) >= 1, raw_replace
        text = text.replace(raw_replace[0], raw_replace[1], 1)
    return text


class Repo:
    """임시 git 저장소: docs/prd(정상 fixture 복제) + experiments/<cycle>."""

    def __init__(self, tmp: Path):
        self.root = tmp
        git(["init", "-q", "."], tmp)
        shutil.copytree(PRD_VALID, tmp / "docs/prd")
        (tmp / "approvals").mkdir()
        for e in ("E1", "E2"):  # 합성 사전 승인 기록 (plan approval.approval_ref가 가리키는 파일)
            (tmp / f"approvals/{e}-plan-approval.md").write_text(f"# SYNTHETIC TEST FIXTURE — {e} 계획 승인 기록(합성)\n", encoding="utf-8")
        git(["add", "-A"], tmp)
        git(["commit", "-qm", "prd"], tmp)

    def freeze(self, cycle: str, plan: str, patch=None, raw_replace=None, protocol=True) -> tuple[int, str]:
        d = self.root / "experiments" / cycle
        d.mkdir(parents=True, exist_ok=True)
        src = self.root / f"plan-{cycle}.json"
        src.write_text(plan_text(plan, patch, raw_replace), encoding="utf-8")
        if protocol:
            (d / "protocol.md").write_text(f"# SYNTHETIC TEST FIXTURE protocol ({plan})\n- 통과 경계: 05 계약 인용\n", encoding="utf-8")
        eid = json.loads(src.read_text(encoding="utf-8"))["experiment"]["id"] if raw_replace is None else f"E{plan[-1]}"
        return run([SCRIPTS / "freeze_experiment.py", "--source", src, "--experiment", eid, "--out", d, "--prd", self.root / "docs/prd"])

    def write_data(self, cycle: str, participants: list, observations: list, p_head: str = P_HEAD, o_head: str = O_HEAD) -> None:
        d = self.root / "experiments" / cycle
        d.mkdir(parents=True, exist_ok=True)
        (d / "participants.csv").write_text("\n".join([p_head, *participants]) + "\n", encoding="utf-8")
        (d / "observations.csv").write_text("\n".join([o_head, *observations]) + "\n", encoding="utf-8")

    def commit(self, msg: str, paths: list | None = None) -> None:
        git(["add", *(paths or ["-A"])], self.root)
        git(["commit", "-qm", msg, "--allow-empty"], self.root)

    def analyze(self, cycle: str, prior: list | None = None, out_name: str = "analysis.json") -> tuple[int, dict | None, str]:
        d = self.root / "experiments" / cycle
        out = d / out_name
        args = [SCRIPTS / "analyze_cycle.py", d, "--out", out, "--prd", self.root / "docs/prd"]
        if prior:
            args += ["--prior", *prior]
        code, text = run(args)
        doc = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
        return code, doc, text


def tamper(repo: Repo, cycle: str, mode: str) -> None:
    d = repo.root / "experiments" / cycle
    lock = json.loads((d / "plan.lock.json").read_text(encoding="utf-8"))
    lock["plan"]["metrics"][0]["pass"]["value"] = "60"
    sys.path.insert(0, str(SCRIPTS))
    import bml_cycle as bc
    b = bc.canonical_bytes(lock)
    (d / "plan.lock.json").write_bytes(b)
    if mode == "value_and_hash":
        (d / "plan.lock.sha256").write_text(f"{bc.sha256_bytes(b)}  plan.lock.json\n", encoding="utf-8")


def run_analysis_case(case: dict, all_cases: dict, tmp: Path | None = None) -> dict:
    """사례 하나를 임시 git 저장소에서 실행. 선택 필드(I2.1): prd_edits_before_freeze, plan_patch(모든 동결에 적용),
    prior_cycle/current_cycle(기본 cycle-1/cycle-2, 이전 사례 없으면 cycle-1), prior_twice, self_prior, tamper_prior,
    participants_header/observations_header, steps.no_protocol."""
    own = tmp is None
    ctx = tempfile.TemporaryDirectory() if own else None
    base = Path(ctx.name) if own else tmp
    try:
        repo = Repo(base)
        if case.get("prd_edits_before_freeze"):
            apply_edits(repo.root / "docs/prd", case["prd_edits_before_freeze"])
            repo.commit("prd edits before freeze")
        patch = case.get("plan_patch")
        steps = case.get("steps", {})
        prior_paths = []
        cur = case.get("current_cycle", "cycle-2" if case.get("prior_case") else "cycle-1")
        if case.get("prior_case"):
            pc = all_cases[case["prior_case"]]
            pcy = case.get("prior_cycle", "cycle-1")
            repo.freeze(pcy, pc["plan"], patch)
            repo.commit("freeze prior")
            repo.write_data(pcy, pc["participants"], pc["observations"])
            repo.commit("data prior")
            repo.analyze(pcy)
            pa = repo.root / f"experiments/{pcy}/analysis.json"
            if case.get("tamper_prior"):
                sys.path.insert(0, str(SCRIPTS))
                import bml_cycle as bc
                doc = json.loads(pa.read_text(encoding="utf-8"))
                for m in doc["metrics"]:
                    m.update(case["tamper_prior"])
                pa.write_bytes(bc.canonical_bytes(doc))
            repo.commit("analysis prior")
            prior_paths = [pa, pa] if case.get("prior_twice") else [pa]
        if steps.get("freeze", True):
            code, text = repo.freeze(cur, case["plan"], patch, protocol=not steps.get("no_protocol"))
            if code != 0:
                return {"exit": code, "doc": None, "out": text, "stage": "freeze", "cycle": cur}
        heads = {"p_head": case.get("participants_header", P_HEAD), "o_head": case.get("observations_header", O_HEAD)}
        if steps.get("data_with_lock"):
            repo.write_data(cur, case["participants"], case["observations"], **heads)
        if steps.get("commit_lock", True):
            repo.commit("freeze")
        if case.get("prd_edits_after_freeze"):
            apply_edits(repo.root / "docs/prd", case["prd_edits_after_freeze"])
            repo.commit("prd future target")
        if not steps.get("data_with_lock"):
            repo.write_data(cur, case["participants"], case["observations"], **heads)
            if steps.get("commit_lock", True):
                repo.commit("data")
            else:  # lock은 커밋하지 않은 채 자료만 커밋
                repo.commit("data", [f"experiments/{cur}/participants.csv", f"experiments/{cur}/observations.csv"])
        if steps.get("protocol_edit"):
            pr = repo.root / f"experiments/{cur}/protocol.md"
            pr.write_text(pr.read_text(encoding="utf-8").replace("05 계약 인용", "≥ 60% (결과 후 수정)"), encoding="utf-8")
            repo.commit("protocol edit")
        if steps.get("tamper"):
            tamper(repo, cur, steps["tamper"])
            repo.commit("tamper")
        if case.get("self_prior"):  # 같은 cycle을 먼저 분석한 결과를 이전 사이클로 전달
            repo.analyze(cur, out_name="analysis-first.json")
            prior_paths = [repo.root / f"experiments/{cur}/analysis-first.json"]
        code, doc, text = repo.analyze(cur, [str(p) for p in prior_paths])
        return {"exit": code, "doc": doc, "out": text, "stage": "analyze", "repo": repo, "cycle": cur}
    finally:
        if own:
            ctx.cleanup()


def check_analysis(case: dict, res: dict) -> list[str]:
    """기대값과 다른 점 목록(빈 목록이면 PASS)."""
    exp, doc, errs = case["expected"], res["doc"], []
    if res["exit"] != exp["exit"]:
        errs.append(f"exit {res['exit']} ≠ {exp['exit']}")
    if doc is None:
        return errs + ["analysis.json 없음"]
    for k in ("validity", "combined_status", "proposal", "pivot_id", "decision_final"):
        if k in exp and doc.get(k) != exp[k]:
            errs.append(f"{k} {doc.get(k)!r} ≠ {exp[k]!r}")
    if exp.get("not_proposal") and doc.get("proposal") == exp["not_proposal"]:
        errs.append(f"proposal이 금지된 {exp['not_proposal']}")
    if doc.get("decision_final") is not False:
        errs.append("decision_final이 false가 아님")
    st = {m["metric_id"]: m["status"] for m in doc.get("metrics", [])}
    for mid, want in exp.get("metrics", {}).items():
        if st.get(mid) != want:
            errs.append(f"{mid} status {st.get(mid)!r} ≠ {want!r}")
    for mid, (n_p, n_o) in exp.get("metric_counts", {}).items():
        m = next((x for x in doc["metrics"] if x["metric_id"] == mid), {})
        if (m.get("n_participants"), m.get("n_observations")) != (n_p, n_o):
            errs.append(f"{mid} counts ({m.get('n_participants')}, {m.get('n_observations')}) ≠ ({n_p}, {n_o})")
    codes = {i["code"] for i in doc.get("issues", [])}
    for c in exp.get("issues", []):
        if c not in codes:
            errs.append(f"issue {c} 없음 (실제 {sorted(codes)})")
    for k, v in exp.get("counts", {}).items():
        if doc.get("counts", {}).get(k) != v:
            errs.append(f"counts.{k} {doc.get('counts', {}).get(k)!r} ≠ {v!r}")
    if "simulated_present" in exp and (doc.get("simulated") is not None) != exp["simulated_present"]:
        errs.append("simulated 블록 존재 여부 불일치")
    return errs


def run_freeze_case(case: dict) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Repo(Path(tmp))
        if case.get("prd_edits"):
            apply_edits(repo.root / "docs/prd", case["prd_edits"])
            repo.commit("prd edits")
        code, out = repo.freeze("cycle-1", case["plan"], case.get("patch"), case.get("raw_replace"))
        if case.get("twice"):
            code, out = repo.freeze("cycle-1", case["plan"], case.get("patch"))
    m = re.findall(r"^(?:FAIL|ok|CHECK)\s+\[([A-Z_]+)\]", out, flags=re.M)
    return {"exit": code, "codes": m, "out": out}


def run_decision_case(case: dict, analysis_cases: dict) -> dict:
    """선택 필드(I2.1): qualitative_status_line(정성 검토 파일의 상태 줄), mutate_after_analysis(관찰 CSV 끝에 붙일 줄)."""
    sys.path.insert(0, str(SCRIPTS))
    import bml_cycle as bc
    with tempfile.TemporaryDirectory() as tmp:
        res = run_analysis_case(analysis_cases[case["base_case"]], analysis_cases, Path(tmp))
        cyc = res["cycle"]
        root = res["repo"].root
        d = root / f"experiments/{cyc}"
        if case["decision"] is not None:
            a = json.loads((d / "analysis.json").read_text(encoding="utf-8"))
            (d / "qualitative-review.md").write_text(
                "# SYNTHETIC TEST FIXTURE — 정성 검토(합성)\n" + case.get("qualitative_status_line", "- 상태: VALID") + "\n", encoding="utf-8")
            (root / f"approvals/{cyc}-decision.md").write_text("# SYNTHETIC TEST FIXTURE — 결정 승인 기록(합성)\n", encoding="utf-8")
            dec = {
                "cycle_id": cyc, "experiment_id": a["experiment_id"],
                "plan_lock_sha256": bc.sha256_file(d / "plan.lock.json"),
                "analysis_sha256": bc.sha256_file(d / "analysis.json"),
                "qualitative_review_ref": f"file:experiments/{cyc}/qualitative-review.md",
                "qualitative_review_status": "VALID",
                "proposal": a["proposal"], "approved_decision": a["proposal"],
                "rationale": "합성 fixture 근거", "approved_by_role": "제품 책임자(합성 fixture)",
                "approval_ref": f"file:approvals/{cyc}-decision.md", "approved_at": "2027-01-07",
                "changed_sections": ["11 Cycle 1"], "limitations": ["합성 자료"], "evidence_based_validation": True,
            }
            dec.update(case["decision"])
            (d / "decision.json").write_text(json.dumps(dec, ensure_ascii=False, indent=2), encoding="utf-8")
            if case.get("mutate_after_analysis"):
                with (d / "observations.csv").open("a", encoding="utf-8") as f:
                    f.write(case["mutate_after_analysis"] + "\n")
        code, out = run([SCRIPTS / "check_decision.py", d])
    codes = re.findall(r"^(?:FAIL|CHECK)\s+\[([A-Z_]+)\]", out, flags=re.M)
    return {"exit": code, "codes": codes or (["OK"] if code == 0 else []), "out": out}
