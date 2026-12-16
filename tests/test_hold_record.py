import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / ".claude/skills/lean-prd/scripts"
sys.path.insert(0, str(SCRIPTS))

import analyze_cycle
import bml_cycle as bc
import draft_hold_record as hold


class HoldRecordTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.cycle = root / "cycle-1"
        self.cycle.mkdir()
        self.prd = root / "prd"
        self.prd.mkdir()
        self.source = """# BML 로그

## 사이클 요약

| Cycle | 날짜 | 가설 | 실험 | 주 지표 결과 | 결정 | 변경된 섹션 |
|---|---|---|---|---|---|---|
| 0 | — | — | — | — | 초기 가정 | 전체 생성 |

## Cycle 0 — 초기 가정

초기 기록

## 검토 메모

기존 검토
"""
        (self.prd / "11-bml-log.md").write_text(self.source)
        analysis, code = analyze_cycle.analyze(self.cycle, None, [])
        self.assertEqual(code, 0)
        (self.cycle / "analysis.json").write_bytes(bc.canonical_bytes(analysis))
        (self.cycle / "field-notes.md").touch()
        (self.cycle / "approval.md").write_text("테스트용 승인 근거")
        self.record = {
            "recorded_on": "2026-12-16", "hypothesis_id": "H1",
            "experiment_label": "E1", "build": "문제 인터뷰",
            "descriptive_measure": "기술통계 확인", "learn": "표본 한계 확인",
            "follow_up": "별도 승인과 동결 이후 재실험",
            "evidence_files": ["field-notes.md"],
        }
        self.strategy = {
            "decision": "PERSEVERE", "approved_by_role": "제품 책임자",
            "approved_on": "2026-12-16", "approval_file": "approval.md",
            "rationale": "현재 방향을 조건부 유지",
        }

    def render(self):
        return hold.render(self.cycle, self.source, self.record)

    def test_hold_without_lock_or_decision_records_learn(self):
        draft = self.render()
        self.assertIn("| 1 | 2026-12-16 | H1 | E1 | 기술통계 별도 | HOLD |", draft)
        self.assertIn("NO\\_FREEZE\\_EVIDENCE", draft)
        self.assertIn("## Cycle 0 — 초기 가정\n\n초기 기록\n\n## 검토 메모\n\n기존 검토", draft)
        self.assertIn("Learn: 표본 한계 확인", draft)
        self.assertIn("가설 검증, 통과 및 MS Go 차단", draft)

    def test_approved_strategy_does_not_change_formal_result(self):
        self.record["strategy"] = self.strategy
        draft = self.render()
        self.assertIn("전략 판단 — 실험 근거 아님: PERSEVERE", draft)
        self.assertIn("정식 판정: HOLD", draft)

    def test_stale_or_upgraded_analysis_rejected(self):
        path = self.cycle / "analysis.json"
        analysis = bc.load_json(path)
        for key, value in (("validity", "VALID"), ("combined_status", "PASS"),
                           ("proposal", "PERSEVERE"), ("decision_final", True)):
            with self.subTest(key=key):
                path.write_text(json.dumps({**analysis, key: value}))
                with self.assertRaises(bc.ContractError):
                    self.render()

    def test_missing_evidence_and_ai_approval_rejected(self):
        self.record["evidence_files"] = ["../outside.md"]
        with self.assertRaises(bc.ContractError):
            self.render()
        self.record["evidence_files"] = ["field-notes.md"]
        self.record["strategy"] = {**self.strategy, "approved_by_role": "AI"}
        with self.assertRaises(bc.ContractError):
            self.render()
        self.record["strategy"] = {**self.strategy, "approval_file": "missing.md"}
        with self.assertRaises(bc.ContractError):
            self.render()

    def test_empty_strategy_approval_rejected(self):
        (self.cycle / "approval.md").write_text("  \n")
        self.record["strategy"] = self.strategy
        with self.assertRaises(bc.ContractError):
            self.render()

    def test_duplicate_cycle_and_multiline_injection_rejected(self):
        draft = self.render()
        with self.assertRaises(bc.ContractError):
            hold.render(self.cycle, draft, self.record)
        self.record["learn"] = "배움\n## Cycle 9"
        with self.assertRaises(bc.ContractError):
            self.render()

    def test_cli_writes_only_separate_candidate_and_refuses_overwrite(self):
        root = self.prd.parent
        record = root / "record.json"
        record.write_text(json.dumps(self.record))
        candidate = root / "candidate"
        candidate.mkdir()
        output = candidate / "11-bml-log.md"
        cmd = [sys.executable, str(SCRIPTS / "draft_hold_record.py"), str(self.cycle),
               "--prd", str(self.prd), "--record", str(record), "--out"]
        base = self.prd / output.name
        self.assertEqual(subprocess.run(cmd + [str(base)], capture_output=True).returncode, 1)
        self.assertEqual(subprocess.run(cmd + [str(output)], capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run(cmd + [str(output)], capture_output=True).returncode, 1)
        self.assertEqual(base.read_text(), self.source)
        self.assertEqual(output.read_text(), self.render())
