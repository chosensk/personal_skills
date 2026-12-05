import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("skill_scan", Path(__file__).parent / "scan.py")
scan = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scan)


class InventoryRegressionTests(unittest.TestCase):
    def test_missing_root_does_not_report_skills_as_deleted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "skills"
            root.mkdir()
            skill = root / "example"
            skill.mkdir()
            (skill / "SKILL.md").write_text("---\nname: example\n---\n", encoding="utf-8")
            previous = scan.inventory([root], None)
            current = {**previous, "roots": [{**previous["roots"][0], "found": False, "resolved": None}], "skills": {}}
            with self.assertRaisesRegex(ValueError, "root.*unavailable"):
                scan.compare(current, previous)

    def test_yaml_unicode_escape_uses_decoded_name_for_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for dirname, name in (("one", '"\\u0066oo"'), ("two", "foo")):
                skill = root / dirname
                skill.mkdir()
                (skill / "SKILL.md").write_text(f"---\nname: {name}\n---\n", encoding="utf-8")
            result = scan.inventory([root], None)
            self.assertFalse(result["errors"])
            self.assertEqual(len(result["duplicates"]["foo"]), 2)

    def test_unsupported_quoted_escape_is_an_explicit_error(self):
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp) / "SKILL.md"
            skill.write_text('---\nname: "a\\xb"\n---\n', encoding="utf-8")
            self.assertTrue(scan.inventory([Path(temp)], None)["errors"])

    def test_empty_name_with_comment_is_not_a_name(self):
        self.assertIsNone(scan.skill_name(b"---\nname: # comment\n---\n"))


if __name__ == "__main__":
    unittest.main()
