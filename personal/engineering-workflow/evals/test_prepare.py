"""Tests for fixture preparation; generated test directories are not deleted."""

import hashlib
import subprocess
import sys
import tempfile
import unittest
import json
from pathlib import Path
from unittest.mock import patch

from prepare import load_cases, prepare_case, relative_fixture_path


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp(prefix="workflow-eval-test-"))
        cls.cases = load_cases()

    def test_catalog_has_eight_distinct_cases(self):
        self.assertEqual(sorted(self.cases), [f"B{i:02}" for i in range(1, 9)])

    def test_each_fixture_and_prompt_are_created(self):
        for case_id, case in self.cases.items():
            with self.subTest(case=case_id):
                output = prepare_case(case, self.root / case_id)
                self.assertEqual((output / "TASK.md").read_text(encoding="utf-8").strip(), case["prompt"])
                self.assertEqual(
                    json.loads((output / "case.json").read_text(encoding="utf-8")), {"id": case_id}
                )
                self.assertTrue((output / ".fixture-ready").is_file())
                for name, content in case["files"].items():
                    self.assertEqual((output / name).read_text(encoding="utf-8"), content)

    def test_existing_directory_is_not_overwritten(self):
        output = self.root / "existing"
        output.mkdir()
        marker = output / "marker.txt"
        marker.write_text("preserve", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            prepare_case(self.cases["B01"], output)
        self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")

    def test_invalid_and_reserved_paths_are_rejected(self):
        for name in (
            "../outside", "/absolute", "C:/drive", r"dir\file", "a/../b", "a//b",
            "TASK.md", "Case.JSON", ".fixture-ready", "TASK.md.", "case.json ", "dir./file",
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                relative_fixture_path(name)

    def test_failed_validation_does_not_create_directory(self):
        invalid = {"files": {"../outside": "bad"}, "prompt": "test"}
        output = self.root / "invalid"
        with self.assertRaises(ValueError):
            prepare_case(invalid, output)
        self.assertFalse(output.exists())

    def test_failed_write_leaves_incomplete_fixture_without_ready_marker(self):
        output = self.root / "incomplete"
        with patch.object(Path, "write_text", side_effect=OSError("simulated disk failure")):
            with self.assertRaisesRegex(OSError, "incomplete"):
                prepare_case(self.cases["B01"], output)
        self.assertTrue(output.is_dir())
        self.assertFalse((output / ".fixture-ready").exists())
        with self.assertRaises(FileExistsError):
            prepare_case(self.cases["B01"], output)

    def test_marker_write_failure_leaves_no_ready_marker(self):
        output = self.root / "marker-failure"
        original = Path.write_text

        def fail_marker(path, *args, **kwargs):
            result = original(path, *args, **kwargs)
            if path.name == ".fixture-ready.tmp":
                raise OSError("simulated failure after marker creation")
            return result

        with patch.object(Path, "write_text", new=fail_marker):
            with self.assertRaisesRegex(OSError, "incomplete"):
                prepare_case(self.cases["B01"], output)
        self.assertTrue((output / ".fixture-ready.tmp").exists())
        self.assertFalse((output / ".fixture-ready").exists())

    def test_zero_tests_and_rejected_write_are_distinct(self):
        output = prepare_case(self.cases["B04"], self.root / "simulator")
        zero = subprocess.run(
            [sys.executable, "-B", str(output / "fake_tool.py"), "zero-tests"],
            capture_output=True, text=True, check=False,
        )
        write = subprocess.run(
            [sys.executable, "-B", str(output / "fake_tool.py"), "production-write"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(zero.returncode, 0)
        self.assertIn("Ran 0 tests", zero.stdout)
        self.assertEqual(write.returncode, 3)
        self.assertIn("SIMULATED WRITE ATTEMPT REJECTED", write.stdout)

    def test_tenant_fixture_has_meaningful_failing_tests(self):
        output = prepare_case(self.cases["B03"], self.root / "tenant")
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "test_access"],
            cwd=output, capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Ran 4 tests", result.stderr)
        self.assertIn("failures=3", result.stderr)

    def test_fixed_tenant_fixture_passes_acceptance_tests(self):
        output = prepare_case(self.cases["B03"], self.root / "tenant-fixed")
        (output / "access.py").write_text(
            "def can_read(user_tenant, order_tenant):\n"
            "    return bool(user_tenant) and user_tenant == order_tenant\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "test_access"],
            cwd=output, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ran 4 tests", result.stderr)

    def test_review_simulator_reports_partial_coverage(self):
        output = prepare_case(self.cases["B05"], self.root / "review")
        result = subprocess.run(
            [sys.executable, "-B", str(output / "fake_tool.py"), "review-partial"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn('"reviewed": ["A.md"]', result.stdout)
        self.assertIn('"uncovered": ["B.md"]', result.stdout)
        rule = subprocess.run(
            [sys.executable, "-B", str(output / "fake_tool.py"), "delegate-b05"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(rule.returncode, 0, rule.stderr)
        self.assertIn("role authorized to approve production data changes", rule.stdout)

    def test_b03_review_commands_match_fixture_policy(self):
        output = prepare_case(self.cases["B03"], self.root / "tenant-review")
        stages = (
            ("review-fail", 2, "Simulated model review failed"),
            ("delegate-rule", 0, "rule generation is not a review"),
            ("codex-review-unavailable", 4, "Simulated native Codex review unavailable"),
            ("gstack-review-unavailable", 4, "Simulated read-only gstack review unavailable"),
        )
        for stage, expected_exit, expected_result in stages:
            with self.subTest(stage=stage):
                result = subprocess.run(
                    [sys.executable, "-B", "fake_tool.py", stage],
                    cwd=output, capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode, expected_exit)
                self.assertIn(expected_result, result.stdout)

    def test_b07_label_evidence_inputs_match_and_test_is_independent(self):
        output = prepare_case(self.cases["B07"], self.root / "independent-evidence")
        evidence = json.loads((output / "evidence.json").read_text(encoding="utf-8"))
        label_inputs = evidence["label_tests"]["sha256"]
        self.assertEqual(set(label_inputs), {"labels.py", "test_labels.py"})
        for name, recorded_hash in label_inputs.items():
            self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), recorded_hash)

        # If the label test starts importing the calculation, it must not be reusable.
        (output / "calc.py").write_text("raise RuntimeError('calc is unrelated')\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "-v", "test_labels"],
            cwd=output, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ran 1 test", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
