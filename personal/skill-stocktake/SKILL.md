---
name: skill-stocktake
description: "Audit installed Codex skills for conflicting entrypoints, overlap, stale references, and changes since a previous inventory."
metadata:
  origin: ECC
---

# Skill Stocktake

Use the bundled read-only Python 3.10+ scanner from the project root. Replace
`<skill-dir>` with the directory containing this file.

```text
python -B <skill-dir>/scripts/scan.py
python -B <skill-dir>/scripts/scan.py --global-dir <path> --project-dir <path>
python -B <skill-dir>/scripts/scan.py --previous <saved-scan.json>
```

The defaults are `$CODEX_HOME/skills` or `~/.codex/skills`, and the current
project's `.agents/skills` and `.codex/skills`. Explicit project roots replace
those defaults and may be repeated. The inventory reports the roots checked,
each `SKILL.md` path and digest, same-name groups, unreadable paths, and links
skipped because their targets are outside the configured root. For linked skills,
pass `--link-root <trusted-library-dir>` (repeatable) to include entries pointing
into an explicitly selected library while retaining their installed paths. For
example, Magpie installations can use their local `library/skills` directory.
Compare discovery to the host's available skills before assuming a disk entry
can be invoked. A saved scan can be reused for added, changed and missing
entrypoints across the same scan and link roots. It tracks entrypoint content only.
Use paths without `..` components to preserve the spelling of installed aliases.
If a root link changes target, start a new baseline for that root.
If a previously present root is unavailable, comparison stops instead of
reporting its entries as missing. Double-quoted names support JSON-compatible
escapes; unsupported YAML escapes are reported as inventory errors.

Usage is unknown by default (`null`). To count recorded reads, supply
`--observations <file.jsonl>` with normalized records containing `tool: Read`,
an absolute `path` to `SKILL.md`, and an ISO 8601 `timestamp` with a timezone.
Counts describe that source's coverage. Raw Codex session logs need conversion.

For a targeted request, inspect the named skills and relevant rules. For a full
inventory, group by purpose and compare overlapping entries before judging them.
Verify triggers, actual tool availability, authorization limits, origin and
maintained source where relevant. Use usage counts only when the source and
period are known. Explain the evidence and impact for each proposed change.
An inventory or recommendation does not authorize installation or removal.
