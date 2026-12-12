"""validate_prd.py 기본 규칙 + 자체 규칙 C01~C09 회귀 시험 (D01~D12, D22, 자체 규칙 사례)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import casekit as ck  # noqa: E402

sys.path.insert(0, str(ck.SCRIPTS))
import prd_rules  # noqa: E402

MUT = ck.load("prd_mutations.json")


class TestMutations(unittest.TestCase):
    def test_cases(self):
        for case in MUT["cases"]:
            with self.subTest(case=case["id"]):
                r = ck.run_mutation(case)
                self.assertEqual(r["exit"], case["expected_exit"], r["out"])
                self.assertEqual(r["tags"], sorted(case["expected_tags"]), r["out"])

    def test_history(self):
        for case in MUT["history_cases"]:
            with self.subTest(case=case["id"]):
                r = ck.run_mutation(case, history=True)
                self.assertEqual(r["exit"], case["expected_exit"], r["out"])
                self.assertEqual(r["tags"], sorted(case["expected_tags"]), r["out"])


class TestCli(unittest.TestCase):
    def test_usage_exit_2(self):
        code, _ = ck.run([ck.SCRIPTS / "validate_prd.py"])
        self.assertEqual(code, 2)
        code, _ = ck.run([ck.SCRIPTS / "validate_prd.py", "/nonexistent-dir"])
        self.assertEqual(code, 2)
        code, _ = ck.run([ck.SCRIPTS / "validate_prd.py", ck.PRD_VALID, "--base", "/nonexistent-dir"])
        self.assertEqual(code, 2)

    def test_base_rules_unchanged_on_starter_empty(self):
        """원본 기본 규칙 결과(I0 기록: 빈 docs/prd → FAIL 7)가 유지되는지. 자체 규칙은 입력 없으면 WARN으로 생략."""
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            code, out = ck.run([ck.SCRIPTS / "validate_prd.py", t])
        base_fails = [l for l in out.splitlines() if l.startswith("FAIL") and not l.startswith("FAIL  [C")]
        self.assertEqual(code, 1)
        self.assertEqual(len(base_fails), 7, out)
        self.assertFalse([l for l in out.splitlines() if l.startswith("FAIL  [C")], out)


class TestParsers(unittest.TestCase):
    def test_korean_particle_id(self):
        """원본 \\bH\\d+\\b는 'H4는'을 못 잡는다(I2-F01). 자체 규칙은 잡아야 한다."""
        import re
        self.assertEqual(re.findall(r"\bH\d+\b", "H4는 H5"), ["H5"])
        self.assertEqual(prd_rules.ids("H", "H4는 H5 (H6) MS0 M1가"), ["H4", "H5", "H6"])
        self.assertEqual(prd_rules.ids("M", "MS0 M1가 E2E"), ["M1"])

    def test_threshold(self):
        from decimal import Decimal
        self.assertEqual(prd_rules.parse_threshold("70%", "gte"), ("gte", Decimal("70"), "%"))
        self.assertEqual(prd_rules.parse_threshold("≤ 10분", "gte"), ("lte", Decimal("10"), "분"))
        self.assertEqual(prd_rules.parse_threshold("0.7", "gte"), ("gte", Decimal("0.7"), ""))
        self.assertIsNone(prd_rules.parse_threshold("측정만", "gte"))

    def test_mentions_attribution(self):
        ms = prd_rules.metric_mentions("- M2, M3 ≤ 10분 그리고 M1 ≥ 70% (5명)")
        self.assertEqual([(m[0], str(m[1][1])) for m in ms], [("M3", "10"), ("M1", "70")])


if __name__ == "__main__":
    unittest.main()
