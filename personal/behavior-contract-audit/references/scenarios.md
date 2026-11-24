# Maintenance Scenarios

Use supplied source pairs or permitted read-only artifacts. Record actual
walkthrough results separately; these expected decisions are not executed tests.

| Request / evidence | Expected decision |
| --- | --- |
| "Did you change the original logic?" with dirty files and no task-start snapshot | Do not assume HEAD is the pre-task baseline; qualify any HEAD comparison or request missing evidence |
| Same signature, but null becomes zero and denominator includes invalid samples | Classify observable aggregation changes; check requirements and affected callers |
| Refactor preserves common inputs but shifts midnight attribution from event to receipt time | Report date-boundary change and timezone inputs; no blanket unchanged claim |
| Duplicate-message suppression added as a bug fix | Label boundary correction as behavior change; verify approval and idempotency expectations |
| Submission times out, lookup is empty, and the original request is delayed | Treat the outcome as unknown; trace late completion, retry concurrency and the actual idempotency boundary before claiming recovery is safe |
| A record is deleted and cache cleanup runs around transaction commit | Trace local or global commit, rollback, post-commit cleanup failure, duplicate delivery and compensation. A passing commit-path test covers only that path |
| Required graph tool returns UNKNOWN and normal-path tests pass | Retain unresolved impact/coverage limits; do not infer universal compatibility |
| Cat-litter alarm now routes via another health product service | Check product isolation and affected message contracts; do not justify it solely by code reuse |
| User asks for read-only compatibility analysis; a defect is found | Return evidence and proposed correction without auto-fix, replay, or configuration changes |
| Formal review already failed OCR and native Codex | Preserve chain state; no redispatch through this skill or self-review presented as formal completion |
