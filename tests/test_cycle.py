"""실험 기준 동결·분석·결정 확인 회귀 시험 (D14~D21, D23, D24, 동결 계약)."""
import sys
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import casekit as ck  # noqa: E402

sys.path.insert(0, str(ck.SCRIPTS))
import bml_cycle as bc  # noqa: E402

CASES = ck.load("cycle_cases.json")
BY_ID = {c["id"]: c for c in CASES["analysis_cases"]}


class TestAnalysis(unittest.TestCase):
    def test_cases(self):
        for case in CASES["analysis_cases"]:
            with self.subTest(case=case["id"]):
                res = ck.run_analysis_case(case, BY_ID)
                self.assertEqual(ck.check_analysis(case, res), [], res["out"])


class TestFreeze(unittest.TestCase):
    def test_cases(self):
        for case in CASES["freeze_cases"]:
            with self.subTest(case=case["id"]):
                r = ck.run_freeze_case(case)
                self.assertEqual(r["exit"], case["expected_exit"], r["out"])
                self.assertIn(case["expected_code"], r["codes"], r["out"])


class TestDecision(unittest.TestCase):
    def test_cases(self):
        for case in CASES["decision_cases"]:
            with self.subTest(case=case["id"]):
                r = ck.run_decision_case(case, BY_ID)
                self.assertEqual(r["exit"], case["expected_exit"], r["out"])
                self.assertIn(case["expected_code"], r["codes"], r["out"])


def metric(pop, pv, fop, fv):
    return {"pass": {"op": pop, "value": pv}, "fail": {"op": fop, "value": fv}}


class TestEngine(unittest.TestCase):
    def test_d18_boundaries_exact(self):
        """D18: 70/50 경계에서 70, 69.999, 50, 49.999 → PASS/GREY/GREY/FAIL, 반올림 전 비교."""
        m = metric("gte", "70", "lt", "50")
        got = [bc.classify(Fraction(Decimal(v)), m) for v in ("70", "69.999", "50", "49.999")]
        self.assertEqual(got, ["PASS", "GREY", "GREY", "FAIL"])
        self.assertEqual(bc.classify(Fraction(209999, 3000), m), "GREY")  # 69.99966… 표시 반올림하면 70.00

    def test_d19_lower_is_better(self):
        """D19: 낮을수록 좋음(통과 ≤10, 실패 >20): 10/11/20/21 → PASS/GREY/GREY/FAIL."""
        m = metric("lte", "10", "gt", "20")
        self.assertEqual([bc.classify(Fraction(v), m) for v in (10, 11, 20, 21)], ["PASS", "GREY", "GREY", "FAIL"])

    def test_d20_combination(self):
        pg = {"kind": "primary_guardrails", "primary_metric_ids": ["M2"], "guardrail_metric_ids": ["M3"]}
        self.assertEqual(bc.combine({"M2": "PASS", "M3": "FAIL"}, pg), "FAIL")
        self.assertEqual(bc.combine({"M2": "PASS", "M3": "GREY"}, pg), "GREY")
        self.assertEqual(bc.combine({"M2": "PASS", "M3": "PASS"}, pg), "PASS")
        al = {"kind": "all", "primary_metric_ids": [], "guardrail_metric_ids": []}
        an = {"kind": "any", "primary_metric_ids": [], "guardrail_metric_ids": []}
        self.assertEqual(bc.combine({"A": "PASS", "B": "FAIL"}, al), "FAIL")
        self.assertEqual(bc.combine({"A": "PASS", "B": "GREY"}, al), "GREY")
        self.assertEqual(bc.combine({"A": "PASS", "B": "FAIL"}, an), "PASS")   # D20b
        self.assertEqual(bc.combine({"A": "FAIL", "B": "FAIL"}, an), "FAIL")
        self.assertEqual(bc.combine({"A": "GREY", "B": "FAIL"}, an), "GREY")
        self.assertEqual(bc.combine({"A": "PASS", "B": "INVALID"}, an), "INVALID")  # 지표 INVALID면 결합 전 무효

    def test_json_strict(self):
        for bad in (b'{"a":1,"a":2}', b'{"a":1.5}', b'{"a":NaN}'):
            with self.assertRaises(bc.ContractError):
                bc.load_json_bytes(bad)
        self.assertEqual(bc.canonical_bytes({"b": "1", "a": "가"}), '{"a":"가","b":"1"}\n'.encode())


if __name__ == "__main__":
    unittest.main()
