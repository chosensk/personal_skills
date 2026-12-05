---
name: verification-loop
description: "Select and report risk-proportionate build, test, security, and change checks for a software change using the project's actual configuration."
metadata:
  origin: ECC
---

# Verification Loop

Use for feature work, refactoring, PR preparation, or when verifying a change.
Project rules and the governing engineering workflow determine required checks,
authorization, formal review, and release gates. This skill provides verification
techniques; it neither dispatches a reviewer nor authorizes writes or releases.

## Choose and run checks

1. Identify the intended behavior, exact changed paths, current baseline, affected
   contracts, environment, and configured project/CI checks. Account for staged,
   unstaged, untracked, and unrelated changes when relevant.
2. Select the smallest meaningful tests, build, type/lint checks and security
   checks that satisfy risk and all applicable mandatory gates. Obtain actual
   commands from the project. Do not add packages, change configuration, run
   formatters, or invoke a side-effecting check without applicable authorization.
3. Run focused checks first, then required wider checks. Record command, exit
   status, relevant test count, scope, environment, and limitations. Zero relevant
   tests or a build with tests skipped does not verify behavior. Distinguish the
   configured coverage threshold, measured value and any aspirational target.
4. Inspect the actual task diff against its correct baseline, including staged
   and untracked content where applicable. A previous commit is not necessarily
   the task baseline. Inspection alone is not a formal code review.
5. Check applicable security and operational effects. A keyword search can triage
   suspicious text but is not a secret or dependency scanner. Report unavailable
   mandatory scanners and do not claim a clean security scan without running one.
6. Reuse valid evidence while its relevant content, inputs, environment and scope
   remain unchanged. Re-run affected checks when they change; do not repeat the
   full suite solely because time passed or a new phase began.

## Report

Separate implemented, verified and formally reviewed states. Record passed,
failed, blocked, not-run and not-applicable checks and their reasons. A required
failure or missing evidence blocks the corresponding completion claim. Do not
claim PR or release readiness unless the applicable gates have actually passed;
commit, push, merge and deployment have separate authorization requirements.
