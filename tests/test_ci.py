"""D25: CI 검증 step의 종료 코드 전파를 로컬 bash로 재현한다. 실제 GitHub Actions 실행은 아님(NOT_RUN 별도 기록)."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import casekit as ck  # noqa: E402

WF = ck.ROOT / ".github/workflows/validate-prd.yml"
MUT = {c["id"]: c for c in ck.load("prd_mutations.json")["cases"]}


def step_script() -> str:
    text = WF.read_text(encoding="utf-8")
    m = re.search(r"# BEGIN validate-script\n(.*?)# END validate-script", text, flags=re.S)
    assert m, "validate-script 마커 없음"
    return "\n".join(line[10:] if line.startswith(" " * 10) else line for line in m.group(1).splitlines())


def run_step(prd_src: Path | None, ref_type: str = "branch", edits=None, readme_only=False) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        shutil.copytree(ck.ROOT / ".claude/skills/lean-prd/scripts", root / ".claude/skills/lean-prd/scripts")
        if prd_src is not None:
            shutil.copytree(prd_src, root / "docs/prd")
            ck.apply_edits(root / "docs/prd", edits or [])
        if readme_only:  # 스타터 상태: docs/prd/README.md만 있음
            (root / "docs/prd").mkdir(parents=True)
            shutil.copy(ck.ROOT / "docs/prd/README.md", root / "docs/prd/README.md")
        env = dict(os.environ, REF_TYPE=ref_type)
        # GitHub의 `shell: bash`는 bash --noprofile --norc -eo pipefail {0}
        p = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step_script()],
                           cwd=root, env=env, capture_output=True, text=True)
        log = (root / "validation/VALIDATION.txt").read_text(encoding="utf-8") if (root / "validation/VALIDATION.txt").exists() else ""
    return p.returncode, log


class TestCiPropagation(unittest.TestCase):
    def test_d25_failure_propagates_and_log_kept(self):
        code, log = run_step(ck.PRD_VALID, edits=MUT["D06"]["edits"])
        self.assertEqual(code, 1)
        self.assertIn("FAIL  [C05]", log)

    def test_valid_prd_passes(self):
        code, log = run_step(ck.PRD_VALID)
        self.assertEqual(code, 0, log)
        self.assertIn("=> 통과", log)

    def test_not_ready_and_tag(self):
        code, log = run_step(None)
        self.assertEqual(code, 0)
        self.assertIn("NOT_READY", log)
        code, log = run_step(None, ref_type="tag")
        self.assertEqual(code, 1)

    def test_starter_readme_only_is_not_ready(self):
        """스타터 docs/prd/README.md만 있으면 PRD가 아니므로 NOT_READY (I2 2차 점검에서 발견한 결함의 회귀 시험)."""
        code, log = run_step(None, readme_only=True)
        self.assertEqual(code, 0, log)
        self.assertIn("NOT_READY", log)

    def test_d25b_original_command_masked_failure(self):
        """원본 workflow 명령(pipefail 없음)은 검증 실패를 숨긴다 — 수정 전 결함 재현."""
        with tempfile.TemporaryDirectory() as t:
            prd = Path(t) / "prd"
            shutil.copytree(ck.PRD_VALID, prd)
            ck.apply_edits(prd, MUT["D06"]["edits"])
            cmd = f'python3 "{ck.SCRIPTS / "validate_prd.py"}" "{prd}" | tee "{Path(t) / "V.txt"}"'
            p = subprocess.run(["bash", "--noprofile", "--norc", "-e", "-c", cmd], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)

    def test_workflow_has_tests_job_and_pipefail(self):
        text = WF.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests", text)
        self.assertGreaterEqual(text.count("set -o pipefail"), 2)
        self.assertIn("if: always()", text)


if __name__ == "__main__":
    unittest.main()
