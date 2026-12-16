"""Render an append-only HOLD record as a new 11-bml-log.md candidate."""
import argparse
import re
from pathlib import Path

import analyze_cycle
import bml_cycle as bc


def plain(value, field):
    value = bc.text(value, field)
    if len(value.splitlines()) != 1 or any(ord(char) < 32 for char in value):
        raise bc.ContractError(f"{field}: 한 줄 텍스트 필요")
    return re.sub(r"([\\`*_{}\[\]<>|~&])", r"\\\1", value)


def evidence(cycle, value):
    path = Path(bc.text(value, "근거 파일"))
    resolved = (cycle / path).resolve()
    if path.is_absolute() or not resolved.is_relative_to(cycle.resolve()) or not resolved.is_file():
        raise bc.ContractError(f"cycle 내 근거 파일 없음: {path}")
    return plain(path.as_posix(), "근거 파일")


def render(cycle, source, record):
    match = re.fullmatch(r"cycle-([1-9]\d*)", cycle.name)
    if not match:
        raise bc.ContractError("cycle-N 디렉터리 필요")
    number = match[1]
    analysis = bc.load_json(cycle / "analysis.json")
    current, code = analyze_cycle.analyze(cycle, None, [])
    # Prior/PRD diagnostics can vary by invocation. The underlying HOLD and its
    # substantive issues must still reproduce from current evidence.
    keys = ("validity", "combined_status", "proposal", "decision_final",
            "lock_sha256", "input_hashes", "counts", "metrics")
    if (code or current["validity"] != "HOLD" or
            any(analysis.get(k) != current[k] for k in keys)):
        raise bc.ContractError("HOLD 분석 결과가 없거나 현재 자료와 불일치")
    reasons = [plain(issue["code"] + " — " + issue["detail"], "보류 사유")
               for issue in current["issues"] if issue["severity"] == "HOLD"]
    if not reasons:
        raise bc.ContractError("보류 사유 없음")
    hypothesis = bc.text(record.get("hypothesis_id"), "hypothesis_id")
    if not re.fullmatch(r"H[1-9]\d*", hypothesis):
        raise bc.ContractError("가설 ID 형식 오류")
    date = bc.real_date(record.get("recorded_on"), "recorded_on").isoformat()
    refs = record.get("evidence_files")
    if not isinstance(refs, list) or not refs:
        raise bc.ContractError("실제 조사 근거 파일 필요")
    refs = ", ".join(evidence(cycle, ref) for ref in refs)
    strategy = record.get("strategy")
    strategy_line = "사용자 승인 전략 판단 미기록."
    if strategy is not None:
        if not isinstance(strategy, dict) or strategy.get("decision") not in ("PERSEVERE", "PIVOT", "KILL", "RERUN", "HOLD"):
            raise bc.ContractError("전략 판단 형식 오류")
        role = plain(strategy.get("approved_by_role"), "전략 승인자 역할")
        if bc.AI_ROLE_RE.search(role):
            raise bc.ContractError("전략 승인자는 사람이어야 함")
        approved_on = bc.real_date(strategy.get("approved_on"), "전략 승인일").isoformat()
        if approved_on > date:
            raise bc.ContractError("기록일 이후 전략 승인")
        approval_file = strategy.get("approval_file")
        ref = evidence(cycle, approval_file)
        if not (cycle / approval_file).read_text(encoding="utf-8").strip():
            raise bc.ContractError("빈 전략 승인 근거")
        rationale = plain(strategy.get("rationale"), "전략 판단 근거")
        strategy_line = f"{strategy['decision']} ({role}, {approved_on}, {ref}) — {rationale}"
    if re.search(rf"^## Cycle {number}(?:\s|$)|^\|\s*{number}\s*\|", source, re.M):
        raise bc.ContractError("이미 기록된 cycle")
    summary = re.search(r"(?m)^## 사이클 요약\n\n(?:\|[^\n]*\n){2,}", source)
    if not summary:
        raise bc.ContractError("기존 사이클 요약 표 없음")
    experiment = bc.text(record.get("experiment_label"), "experiment_label")
    if not re.fullmatch(r"E[1-9]\d*(?:-r[1-9]\d*)?", experiment):
        raise bc.ContractError("실험 ID 형식 오류")
    if current.get("experiment_id") and experiment.split("-")[0] != current["experiment_id"]:
        raise bc.ContractError("실험 ID가 분석과 불일치")
    fields = {key: plain(record.get(key), key)
              for key in ("build", "descriptive_measure", "learn", "follow_up")}
    row = f"| {number} | {date} | {hypothesis} | {experiment} | 기술통계 별도 | HOLD | 11 기록 추가 |\n"
    updated = source[:summary.end()] + row + source[summary.end():]
    return updated + ("" if updated.endswith("\n") else "\n") + f"""
## Cycle {number} — {date} — 대상 가설: {hypothesis}
- Build: {fields['build']}
- Measure (실제 조사 기술통계): {fields['descriptive_measure']}
- 근거: experiments/{cycle.name}/ — {refs}
- 정식 판정: HOLD. 사전 요건 미충족으로 가설 검증, 통과 및 MS Go 차단.
- 보류 사유: {', '.join(reasons)}
- Learn: {fields['learn']}
- 전략 판단 — 실험 근거 아님: {strategy_line}
- 후속 실험 계획 (조건부): {fields['follow_up']}
- 변경된 섹션: 11 사이클 요약 및 Learn 기록.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cycle", type=Path)
    parser.add_argument("--prd", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        base = args.prd / "11-bml-log.md"
        if args.out.name != base.name or args.out.resolve().is_relative_to(args.prd.resolve()):
            raise bc.ContractError("별도 후보 경로의 11-bml-log.md 필요")
        if args.out.resolve().is_relative_to(args.cycle.resolve()):
            raise bc.ContractError("실험 증빙 밖의 후보 경로 필요")
        source = base.read_bytes().decode("utf-8")
        draft = render(args.cycle, source, bc.load_json(args.record))
        with args.out.open("x", encoding="utf-8", newline="") as file:
            file.write(draft)
    except (bc.ContractError, OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"HOLD 기록 후보 거부 — {error}\n")


if __name__ == "__main__":
    main()
