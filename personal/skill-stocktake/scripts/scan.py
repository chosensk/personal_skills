"""Inventory Codex skill entrypoints and compare saved scan results."""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat


def path_key(path):
    absolute = Path.cwd() / path
    if ".." in absolute.parts:
        raise ValueError(f"use a path without parent components: {path}")
    return os.path.normcase(str(absolute))


def skill_name(content):
    lines = content.decode("utf-8-sig").splitlines()
    if lines and lines[0] == "---":
        for line in lines[1:]:
            if line == "---":
                break
            match = re.fullmatch(r"name:\s*(.*?)\s*", line)
            if match:
                value = match.group(1)
                if value.startswith('"'):
                    try:
                        value, end = json.JSONDecoder().raw_decode(value)
                        if not isinstance(value, str) or not re.fullmatch(r"\s*(?:#.*)?", match.group(1)[end:]):
                            raise ValueError("invalid trailing content")
                    except ValueError as error:
                        raise ValueError("unsupported or invalid double-quoted skill name") from error
                elif value.startswith("'"):
                    quoted = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", value)
                    if not quoted:
                        raise ValueError("invalid single-quoted skill name")
                    value = quoted.group(1).replace("''", "'")
                else:
                    value = "" if value.startswith("#") else re.split(r"\s+#", value, maxsplit=1)[0]
                return value.strip() or None
    return None


def usage_counts(source, now):
    counts = defaultdict(lambda: [0, 0])
    with source.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                if event["tool"] != "Read":
                    continue
                path = Path(event["path"])
                timestamp = re.sub(
                    r"([.,])(\d+)(?=Z$|[+-])",
                    lambda match: "." + match[2][:6].ljust(6, "0"),
                    event["timestamp"],
                )
                time = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                if not path.is_absolute() or time.utcoffset() is None:
                    raise ValueError("expected an absolute path and timezone")
                key = path_key(path)
            except (KeyError, AttributeError, TypeError, ValueError) as error:
                raise ValueError(f"invalid observation at line {number}") from error
            age = now - time
            if timedelta(0) <= age <= timedelta(days=30):
                values = counts[key]
                values[1] += 1
                values[0] += age <= timedelta(days=7)
    return counts


def inventory(roots, observations, link_roots=()):
    now = datetime.now(timezone.utc)
    usage = usage_counts(observations, now) if observations is not None else None
    result = {
        "schema_version": 1, "roots": [], "skills": {}, "duplicates": {},
        "link_roots": [], "skipped_links": [], "errors": [],
    }
    names = defaultdict(list)
    allowed_links = []
    for path in link_roots:
        path_key(path)
        try:
            target = path.resolve(strict=True)
        except (OSError, RuntimeError) as error:
            raise ValueError(f"cannot resolve link root {path}: {error}") from error
        if not stat.S_ISDIR(target.stat().st_mode):
            raise ValueError(f"link root is not a directory: {path}")
        allowed_links.append(target)
    result["link_roots"] = sorted({path_key(path) for path in allowed_links})

    def scan(path, boundary, resolved, ancestors):
        try:
            if resolved in ancestors:
                return
            for entry in sorted(path.iterdir()):
                if entry.name in {".git", "node_modules", "__pycache__"}:
                    continue
                try:
                    target = entry.resolve(strict=True)
                    if not any(target.is_relative_to(root) for root in (boundary, *allowed_links)):
                        result["skipped_links"].append(str(entry))
                        continue
                    mode = target.stat().st_mode
                    if entry.name == "SKILL.md":
                        if not stat.S_ISREG(mode):
                            raise ValueError("entrypoint is not a regular file")
                        data = target.read_bytes()
                        name = skill_name(data)
                        key = path_key(entry)
                        if key in result["skills"]:
                            continue
                        counts = usage.get(key, (0, 0)) if usage is not None else (None, None)
                        result["skills"][key] = {
                            "name": name, "sha256": hashlib.sha256(data).hexdigest(),
                            "use_7d": counts[0], "use_30d": counts[1],
                        }
                        if name:
                            names[name].append(key)
                    elif stat.S_ISDIR(mode):
                        scan(entry, boundary, target, ancestors | {resolved})
                except (OSError, RuntimeError, ValueError) as error:
                    result["errors"].append(f"{entry}: {error}")
        except (OSError, RuntimeError) as error:
            result["errors"].append(f"{path}: {error}")

    for root in dict.fromkeys(path_key(root) for root in roots):
        path = Path(root)
        entry = {"path": root, "found": False, "resolved": None}
        result["roots"].append(entry)
        try:
            path.lstat()
        except FileNotFoundError:
            continue
        except OSError as error:
            result["errors"].append(f"{path}: {error}")
            continue
        try:
            boundary = path.resolve(strict=True)
            if not stat.S_ISDIR(boundary.stat().st_mode):
                raise ValueError("scan root is not a directory")
            entry["found"] = True
            entry["resolved"] = path_key(boundary)
            scan(path, boundary, boundary, set())
        except (OSError, RuntimeError, ValueError) as error:
            result["errors"].append(f"{path}: {error}")
    result["duplicates"] = {name: paths for name, paths in sorted(names.items()) if len(paths) > 1}
    return result


def compare(current, previous):
    if (not isinstance(previous, dict) or previous.get("schema_version") != 1 or
            current["link_roots"] != previous.get("link_roots", []) or
            {item["path"] for item in current["roots"]} != {item["path"] for item in previous["roots"]}):
        raise ValueError("the saved scan must use the same schema and roots")
    if current["errors"] or previous["errors"]:
        raise ValueError("resolve inventory errors before comparing scans")
    for root in previous["roots"]:
        if root["found"] and not root.get("resolved"):
            raise ValueError("saved scan has no resolved root identity; take a new baseline")
    previous_targets = {root["path"]: root.get("resolved") for root in previous["roots"]}
    for root in current["roots"]:
        target = previous_targets[root["path"]]
        if target and not root["found"]:
            raise ValueError(f"scan root unavailable: {root['path']}; restore it before comparing")
        if root["found"] and target and root["resolved"] != target:
            raise ValueError(f"scan root target changed: {root['path']}; take a new baseline")
    before, after = previous["skills"], current["skills"]
    if not isinstance(before, dict):
        raise ValueError("saved skills must be an object keyed by path")
    return {
        "added": sorted(after.keys() - before.keys()),
        "changed": sorted(path for path in before.keys() & after.keys()
                          if before[path]["sha256"] != after[path]["sha256"]),
        "missing": sorted(before.keys() - after.keys()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--global-dir", type=Path)
    parser.add_argument("--project-dir", action="append", type=Path)
    parser.add_argument("--link-root", action="append", type=Path, default=[])
    parser.add_argument("--observations", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    codex_dir = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    roots = [args.global_dir or codex_dir / "skills"]
    roots.extend(args.project_dir or [Path(".agents/skills"), Path(".codex/skills")])
    try:
        result = inventory(roots, args.observations, args.link_root)
        if args.previous:
            with args.previous.open(encoding="utf-8-sig") as stream:
                result["changes"] = compare(result, json.load(stream))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
