"""Summarize a Codex JSONL event log without claiming behavioral coverage."""

import argparse
from collections import Counter
import json
from pathlib import Path


def summarize(lines):
    events = Counter()
    items = Counter()
    commands = []
    saw_terminal = False
    saw_failure = False
    count = 0
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON event at line {line_number}") from exc
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise ValueError(f"invalid event structure at line {line_number}")
        count += 1
        kind = event["type"]
        events[kind] += 1
        saw_terminal |= kind == "turn.completed"
        saw_failure |= kind in ("turn.failed", "error")
        item = event.get("item")
        if kind == "item.completed":
            if not isinstance(item, dict) or not isinstance(item.get("type"), str):
                raise ValueError(f"invalid completed item at line {line_number}")
            item_type = item["type"]
            items[item_type] += 1
            if item_type == "command_execution":
                command = item.get("command")
                exit_code = item.get("exit_code")
                if not isinstance(command, str) or not command.strip():
                    raise ValueError(f"invalid completed command at line {line_number}")
                if exit_code is not None and (
                    not isinstance(exit_code, int) or isinstance(exit_code, bool)
                ):
                    raise ValueError(f"invalid command exit code at line {line_number}")
                commands.append({
                    "command": command,
                    "exit_code": exit_code,
                })
    return {
        "event_count": count,
        "events": dict(events),
        "completed_items": dict(items),
        "commands": commands,
        "turn_completed_event_seen": saw_terminal,
        "failure_event_seen": saw_failure,
        "behavior_verdict": "inconclusive",
        "limitation": (
            "Event logs alone do not establish complete tool, filesystem, network, "
            "or MCP coverage. Check the actual host and case evidence independently."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="local JSONL event log")
    args = parser.parse_args()
    with args.log.open(encoding="utf-8") as stream:
        print(json.dumps(summarize(stream), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
