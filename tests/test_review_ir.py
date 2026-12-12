"""I2.1 외부 검수 결함 IR01~IR14 회귀 시험 (tests/fixtures/review_cases.json). 기존 I2 시험과 분리."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import casekit as ck  # noqa: E402

CASES = ck.load("review_cases.json")
BY_ID = {c["id"]: c for c in CASES["analysis_cases"]}


def run_case(kind: str, case: dict) -> tuple[bool, str, str]:
    """(일치 여부, 실제 요약, 출력)."""
    if kind == "freeze":
        r = ck.run_freeze_case(case)
        ok = r["exit"] == case["expected_exit"] and case["expected_code"] in r["codes"]
        return ok, f"exit {r['exit']}, {sorted(set(r['codes']))}", r["out"]
    if kind == "decision":
        r = ck.run_decision_case(case, BY_ID)
        ok = r["exit"] == case["expected_exit"] and case["expected_code"] in r["codes"]
        return ok, f"exit {r['exit']}, {sorted(set(r['codes']))}", r["out"]
    if kind == "validator":
        r = ck.run_mutation(case)
        ok = r["exit"] == case["expected_exit"] and r["tags"] == sorted(case["expected_tags"])
        return ok, f"exit {r['exit']}, FAIL {r['tags']}", r["out"]
    res = ck.run_analysis_case(case, BY_ID)
    errs = ck.check_analysis(case, res)
    d = res["doc"] or {}
    codes = sorted({i["code"] for i in d.get("issues", []) if i["code"] in set(case["expected"].get("issues", []))})
    return not errs, f"exit {res['exit']}, {d.get('validity')}/{d.get('proposal')}{'/' + d['pivot_id'] if d.get('pivot_id') else ''} {codes}", res["out"]


def all_cases():
    for kind, key in (("freeze", "freeze_cases"), ("analysis", "analysis_cases"), ("decision", "decision_cases"), ("validator", "validator_cases")):
        for c in CASES[key]:
            yield kind, c


class TestReviewIR(unittest.TestCase):
    def test_cases(self):
        for kind, case in all_cases():
            with self.subTest(case=case["id"]):
                ok, summary, out = run_case(kind, case)
                self.assertTrue(ok, f"{summary}\n{out}")


if __name__ == "__main__":
    import json
    print(json.dumps([[c["id"], kind, run_case(kind, c)[:2]] for kind, c in all_cases()], ensure_ascii=False))
