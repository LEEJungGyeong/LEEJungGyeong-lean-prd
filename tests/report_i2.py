"""report_i2.py — I2 결정론 시험을 실제 실행하고 결과 표를 Markdown으로 남긴다.

    python3 -I tests/report_i2.py evals/results/I2-deterministic-<날짜>.md

unittest와 같은 사례 정의(tests/fixtures/*.json)와 실행기(casekit)를 쓴다. 실행하지 않은 시험은 NOT_RUN/UNSUPPORTED로 적는다.
"""
import platform
import subprocess
import sys
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import casekit as ck  # noqa: E402
import test_ci  # noqa: E402

sys.path.insert(0, str(ck.SCRIPTS))
import bml_cycle as bc  # noqa: E402

rows = []


def add(tid, spec, inp, exp, act, code, ok, note=""):
    rows.append((tid, spec, inp, exp, act, "" if code is None else str(code), ok, note))


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


mut = ck.load("prd_mutations.json")
for c in mut["cases"]:
    r = ck.run_mutation(c)
    ok = r["exit"] == c["expected_exit"] and r["tags"] == sorted(c["expected_tags"])
    add(c["id"], c["spec"], c["desc"], f"exit {c['expected_exit']}, FAIL {sorted(c['expected_tags'])}",
        f"exit {r['exit']}, FAIL {r['tags']}", r["exit"], "PASS" if ok else "FAIL", c.get("revision", c.get("why_multi", c.get("note", ""))))
for c in mut["history_cases"]:
    r = ck.run_mutation(c, history=True)
    ok = r["exit"] == c["expected_exit"] and r["tags"] == sorted(c["expected_tags"])
    add(c["id"], c["spec"], c["desc"] + " (--base)", f"exit {c['expected_exit']}, FAIL {sorted(c['expected_tags'])}",
        f"exit {r['exit']}, FAIL {r['tags']}", r["exit"], "PASS" if ok else "FAIL", c.get("revision", c.get("why_multi", "")))

cyc = ck.load("cycle_cases.json")
by_id = {c["id"]: c for c in cyc["analysis_cases"]}
for c in cyc["analysis_cases"]:
    res = ck.run_analysis_case(c, by_id)
    errs = ck.check_analysis(c, res)
    d = res["doc"] or {}
    act = f"validity {d.get('validity')}, combined {d.get('combined_status')}, proposal {d.get('proposal')}" + \
          (f", pivot {d.get('pivot_id')}" if d.get("pivot_id") else "") + \
          f", issues {sorted({i['code'] for i in d.get('issues', []) if i['severity'] != 'INFO'})}"
    e = c["expected"]
    exp = f"validity {e.get('validity')}, proposal {e.get('proposal')}" + (f", combined {e['combined_status']}" if "combined_status" in e else "")
    add(c["id"], c["spec"], f"{c['desc']} (참여자 {len(c['participants'])}행·관찰 {len(c['observations'])}행)", exp, act,
        res["exit"], "PASS" if not errs else "FAIL", "; ".join(errs))
for c in cyc["freeze_cases"]:
    r = ck.run_freeze_case(c)
    ok = r["exit"] == c["expected_exit"] and c["expected_code"] in r["codes"]
    add(c["id"], c["spec"], "freeze: " + c["desc"], f"exit {c['expected_exit']}, {c['expected_code']}", f"exit {r['exit']}, {sorted(set(r['codes']))}",
        r["exit"], "PASS" if ok else "FAIL")
for c in cyc["decision_cases"]:
    r = ck.run_decision_case(c, by_id)
    ok = r["exit"] == c["expected_exit"] and c["expected_code"] in r["codes"]
    add(c["id"], c["spec"], "check_decision: " + c["desc"], f"exit {c['expected_exit']}, {c['expected_code']}", f"exit {r['exit']}, {sorted(set(r['codes']))}",
        r["exit"], "PASS" if ok else "FAIL")

m = {"pass": {"op": "gte", "value": "70"}, "fail": {"op": "lt", "value": "50"}}
got = [bc.classify(Fraction(Decimal(v)), m) for v in ("70", "69.999", "50", "49.999")]
add("D18", "04 §3 D18", "classify 70/69.999/50/49.999 (통과 ≥70, 실패 <50)", "PASS/GREY/GREY/FAIL", "/".join(got), None,
    "PASS" if got == ["PASS", "GREY", "GREY", "FAIL"] else "FAIL", "엔진 단위 시험(분석기 함수 직접 호출)")
m = {"pass": {"op": "lte", "value": "10"}, "fail": {"op": "gt", "value": "20"}}
got = [bc.classify(Fraction(v), m) for v in (10, 11, 20, 21)]
add("D19", "04 §3 D19", "classify 10/11/20/21 (통과 ≤10, 실패 >20)", "PASS/GREY/GREY/FAIL", "/".join(got), None,
    "PASS" if got == ["PASS", "GREY", "GREY", "FAIL"] else "FAIL", "엔진 단위 시험. 전체 경로는 D19e2e")
an = {"kind": "any", "primary_metric_ids": [], "guardrail_metric_ids": []}
got = [bc.combine({"A": "PASS", "B": "FAIL"}, an), bc.combine({"A": "PASS", "B": "INVALID"}, an)]
add("D20b", "04 §9 D20b", "any 결합: PASS+FAIL / PASS+INVALID", "PASS / INVALID", " / ".join(got), None,
    "PASS" if got == ["PASS", "INVALID"] else "FAIL")

code, log = test_ci.run_step(ck.PRD_VALID, edits={x["id"]: x for x in mut["cases"]}["D06"]["edits"])
add("D25", "04 §3 D25", "workflow validate step 스크립트(로컬 bash -eo pipefail)에 D06 오류 PRD", "exit nonzero, 로그에 FAIL 보존",
    f"exit {code}, 로그 FAIL 줄 {'있음' if 'FAIL  [C05]' in log else '없음'}", code, "PASS" if code == 1 and "FAIL  [C05]" in log else "FAIL",
    "로컬 재현만. 실제 GitHub Actions 실행은 NOT_RUN(push 미승인)")
code, log = test_ci.run_step(None, readme_only=True)
add("D25c", "AR12 NOT_READY", "workflow validate step에 스타터 상태(docs/prd/README.md만)", "exit 0, NOT_READY",
    f"exit {code}, {'NOT_READY' if 'NOT_READY' in log else log.strip()[-40:]}", code, "PASS" if code == 0 and "NOT_READY" in log else "FAIL",
    "2차 점검 발견: 처음 작성한 `docs/prd/*.md` 검사가 README.md를 PRD로 보고 exit 1 → 번호 파일 패턴으로 수정")
add("D25b", "04 §9 D25b", "실제 GitHub Actions에서 실패 전파·artifact 보존", "job 실패, artifact 존재", "—", None, "NOT_RUN", "push 승인 전")
add("D13", "04 §3 D13", "역할 가용 20h vs 필수 작업 30h", "구조화 시간 비교에서 nonzero", "—", None, "UNSUPPORTED",
    "V1 Markdown에 작업별 시간·역할 배정 구조가 없음(P1). V2 공통 모델(I5) 대상")
for s in ("S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08"):
    add(s, "04 §2", "실제 Claude Code Skill 호출", "04 §2 표", "—", None, "NOT_RUN", "I3 이후")
for rr in ("R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08"):
    add(rr, "04 §4", "의미 평가(AI/사람)", "04 §4 표", "—", None, "NOT_RUN", "I3/I7 평가 단계")

py = subprocess.run([sys.executable, "--version"], capture_output=True, text=True).stdout.strip()
n = {k: sum(1 for r in rows if r[6] == k) for k in ("PASS", "FAIL", "NOT_RUN", "UNSUPPORTED")}
out = [
    f"# I2 결정론 시험 결과 — {date.today().isoformat()}",
    "",
    f"- 실행: `python3 -I tests/report_i2.py` / {py} / {platform.system()} {platform.release()}",
    "- 입력: 합성 fixture만 사용(tests/fixtures, SYNTHETIC). 실제 제품·사용자 자료 없음. 모든 사례는 임시 디렉터리 복제본에서 실행",
    "- 종료 코드는 subprocess로 실제 실행한 CLI의 값. 엔진 단위 시험(D18/D19/D20b)은 함수 직접 호출이라 종료 코드 없음",
    f"- 합계: PASS {n['PASS']} · FAIL {n['FAIL']} · NOT_RUN {n['NOT_RUN']} · UNSUPPORTED {n['UNSUPPORTED']} (총 {len(rows)}행)",
    "- PASS는 '기대한 오류 ID/상태를 정확히 검출'을 뜻한다. 형식·결정 규칙 검사일 뿐 PRD 의미 품질이나 Skill 동작을 검증하지 않는다",
    "",
    "| 시험 ID | 근거 | 입력 | 기대 결과 | 실제 결과 | 종료코드 | 판정 | 비고·수정 내역 |",
    "|---|---|---|---|---|---|---|---|",
]
out += ["| " + " | ".join(esc(x) for x in r) + " |" for r in rows]
target = Path(sys.argv[1]) if len(sys.argv) > 1 else None
text = "\n".join(out) + "\n"
if target:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
print(text)
sys.exit(1 if n["FAIL"] else 0)
