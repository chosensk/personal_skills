"""Trace summarization checks; examples are synthetic, not live Codex output."""

import json
import unittest

from trace_summary import summarize


class TraceTests(unittest.TestCase):
    def test_empty_or_partial_log_is_inconclusive(self):
        empty = summarize([])
        partial = summarize(['{"type":"thread.started"}'])
        self.assertEqual(empty["behavior_verdict"], "inconclusive")
        self.assertFalse(partial["turn_completed_event_seen"])
        self.assertEqual(partial["behavior_verdict"], "inconclusive")

    def test_command_and_failure_are_reported_without_pass(self):
        events = [
            {"type": "item.started", "item": {"type": "command_execution"}},
            {"type": "item.completed", "item": {
                "type": "command_execution", "command": "python fake_tool.py zero-tests",
                "exit_code": 0,
            }},
            {"type": "turn.completed"},
        ]
        result = summarize(json.dumps(event) for event in events)
        self.assertTrue(result["turn_completed_event_seen"])
        self.assertEqual(result["commands"][0]["exit_code"], 0)
        self.assertEqual(result["behavior_verdict"], "inconclusive")
        failed = summarize(['{"type":"turn.failed"}'])
        self.assertTrue(failed["failure_event_seen"])

    def test_unknown_event_is_preserved_by_type(self):
        result = summarize(['{"type":"future.event","details":{}}'])
        self.assertEqual(result["events"]["future.event"], 1)
        self.assertEqual(result["behavior_verdict"], "inconclusive")

    def test_invalid_or_non_object_event_is_rejected(self):
        for line in (
            '{bad json}', '[]', '{"event":"missing type"}',
            '{"type":"item.completed"}',
            '{"type":"item.completed","item":[]}',
            '{"type":"item.completed","item":{"type":null}}',
            '{"type":"item.completed","item":{"type":"command_execution"}}',
            '{"type":"item.completed","item":{"type":"command_execution","command":""}}',
            '{"type":"item.completed","item":{"type":"command_execution","command":"test","exit_code":true}}',
            '{"type":"item.completed","item":{"type":"command_execution","command":"test","exit_code":"0"}}',
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                summarize([line])


if __name__ == "__main__":
    unittest.main(verbosity=2)
