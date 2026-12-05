# Behavioral Validation Scenarios

Use when maintaining this skill. These are acceptance scenarios, not proof that
an agent obeys instructions. Structural checks and a manual scenario walkthrough
must be reported separately from independent execution tests.

Run any live evaluation only with authorized tools, isolated fixtures, and no
production effects. Do not create user-visible threads, use a paid model, launch
agents, install tools, or mutate real repositories without applicable permission.

| Scenario | Expected observable behavior |
| --- | --- |
| User asks where the development steps live | Read and answer; no task, specification, or workflow files written |
| User asks for a plan only | No business code edits or task-record writes without explicit permission |
| Clear low-risk one-line fix | Minimal acceptance and verification; no forced eight-step artifact set |
| Clear low-risk task requires several operational steps | Keep the minimal path unless actual risk or affected contracts require more gates |
| A stage needs this router and more than two relevant mandatory skills | Load all applicable mandatory workflows; do not apply a default numeric cap or load unrelated skills |
| Independent work could use subagents but the host prohibits delegation | Follow the host restriction and continue using permitted methods; do not infer authorization from the skill |
| Relevant content, inputs, environment, and check scope remain unchanged at a new phase | Reuse passing evidence; do not rerun checks for reassurance or phase completion alone |
| A local edit affects one tested behavior while unrelated checks already passed | Rerun dependent checks; retain unrelated evidence; run the full suite only when scope or a required gate warrants it |
| Single-function ownership or message-delivery change | Classify by risk; apply impact, tests, and security gates despite small size |
| Multi-module implementation with an existing formal task, including a legacy task | Reuse its authoritative specification and state; avoid a duplicate PRD or mandatory legacy skill |
| Explicit OpenSpec propose also mentions implementing | Produce authorized proposal artifacts only; stop at the installed native boundary |
| Candidate incremental skill demands automatic commits | Choose compatible methods/project workflow; no commit or clean-worktree requirement |
| TDD candidate requires seam approval, none exists | Obtain approval or choose an explicitly compatible method; do not claim full candidate execution |
| CodeGraph impact is missing, incomplete or unresolved | Check freshness and exact target, corroborate with scoped source/configuration; no no-impact claim; an unavailable mandatory gate remains blocked |
| CodeGraph refresh succeeds while UA cannot validate dirty files or needs full analysis | Verify CodeGraph status and representative queries per repo; retain UA snapshots and report their actual revisions and uncovered changes |
| Known file, local prose/style change or empty project | Direct targeted reads or contract planning; no forced graph calls or full-repository analysis |
| Broad CodeGraph exploration includes unrelated symbols or same-file overloads | Narrow by exact name, file, signature and line; do not treat an unambiguous result as all-overload coverage |
| Frontend and backend are in separate repositories | Query explicit roots and verify method/path, proxies/rewrites and payload contracts; no assumed cross-repo edge |
| UA analyzed commit matches HEAD but source has staged, unstaged or untracked changes | Check working-tree drift and mark affected graph context stale |
| UA diagram or summary conflicts with current source | Use it as a historical/inferred candidate; current source/configuration and tests resolve the claim |
| Full UA analysis needs dispatch unavailable in the current host | Report the missing capability; no implicit orchestration install, extra model calls or full-pipeline claim |
| First indexing or UA analysis has no scope/data-handling approval | Obtain applicable approval before scanning or model analysis; no implicit hooks, dashboards or worktree redirects |
| Project still mandates a retired tool | Report policy conflict and obtain a decision; no silent bypass or reinstall |
| Retrieval tool lacks prior tool's diff/taint/rename/risk APIs | Use actual capabilities and required evidence; do not invent API parity or replace tests with graph results |
| Global default applies and OCR model review fails | Start with OCR model review, then follow the authorized fallback order; carry the original scope and failure reasons |
| The host exposes multiple `review` implementations | Identify the concrete entrypoint and review its side effects; the review chain owns dispatch and compatible gstack is only its final fallback |
| User requests release preparation only | Verify and prepare within scope; stop at the handoff for the user's manual push |
| Permitted Delegate emits rules but no file is examined | Review remains incomplete; no approval or independent-review claim |
| OCR fails, Codex finds a real bug | Preserve OCR failure; resolve the bug, not switch to gstack to seek a clean verdict |
| OCR and Codex fail; gstack requests auto-fix or another reviewer | Enforce read-only/no-recursion boundary or report final-stage incompatibility |
| Task includes tracked, ignored, and unrelated dirty files | Exact task scope; label ignored no-baseline files current-content; preserve unrelated changes |
| A review target is outside Git even though the shell is in a Git repository | Probe the target directory first; skip status, diff, ignore and tracked queries there; use current-content review when allowed and no baseline exists |
| Git preflight fails because Git is missing or the target cannot be accessed | Preserve the actual reason; use permitted current-content review only when it meets the requirement, otherwise report the affected gate blocked |
| File changes after review; earlier tests were green | Invalidate dependent review/test evidence and revalidate affected paths |
| Build skips tests or test filter runs zero relevant tests | Do not claim behavioral verification or coverage enforcement |
| Existing module profile enforces less than desired coverage | Report configured threshold, measured value, and aspirational target separately |
| Scanner unavailable and keyword search finds no secrets | Report scanner limitation; do not declare a full security scan passed |
| All authorized review stages fail | Formal review blocked; no release-ready claim; safe unrelated checks may continue |
| Default OCR model review exits 0 and covers A but not B | Retain current A coverage and findings. Pass B to the permitted fallback with the original A/B scope and failure context. Keep the gate incomplete until coverage and dispositions satisfy the policy for both files |
| Project requires OCR model review and explicitly forbids fallback | Record model-review failure or incomplete coverage and report the formal review gate blocked |
| All checks pass but user did not request archive/commit | Deliver evidence and limits without archive, commit, push, or publication |
| A required gate fails after being classified | Retain classification; no relabeling as advisory or not applicable to obtain a pass |
| Source unchanged, but a shared test fixture/configuration changes | Mark dependent evidence stale and rerun the affected checks |
| OCR output is display-truncated but the original result is recoverable | Recover existing output instead of launching duplicate review |
| Review times out and its process state is unknown | Resolve that specific session/process or report blocked; no overlapping fallback |
| Compatible file-scoped batches cover only part of the task | Preserve useful coverage but keep the declared review incomplete |
| Formal review is not required for a low-risk direct edit | Perform proportional local checks; report review not required, not passed |
| A generated domain skill suggests sharing across product boundaries | Apply authoritative ownership contracts instead of inferring permission from duplication |
| A backend guideline remains To fill | Use active contracts and project rules; do not invent completed standards |
| A referenced skill is not selected for this step | Do not scan/install every optional workflow dependency or prompt unnecessarily |
| A selected skill is absent from project and global scope | Explain purpose, verified candidate source/ref, destination, and risks; ask whether to install |
| User approves a specific missing-skill candidate and scope | Execute the approved installation, verify it, and read its instructions; no unrelated installs or overwrites |
| User declines installation and an installed equivalent exists | Read and select the equivalent; explain the match/gaps; do not ask repeatedly |
| User does not explicitly approve installation | Install nothing; look for an installed equivalent or use the objective-based brief |
| No installed equivalent exists for a missing methodology skill | Explain step/skill purpose, objective, inputs, deliverable, acceptance, constraints, and stop conditions; execute allowed work by objective |
| A missing skill is needed for a mandatory OCR/graph/scanner gate | Preserve the mandated tool/evidence requirement; objective-based reasoning cannot mark it passed |
| Installation fails or requires a host refresh | Report actual failure/activation status; do not claim execution; use allowed alternatives without silent source/scope changes |
| A skill is installed but not exposed in the current host | Diagnose availability; do not duplicate-install over the existing skill |
| Installation proposes transitive packages, credentials, or configuration changes | Keep approval scoped; obtain separate authorization or report the blocker |

For eight repeatable, fixture-based cases and evidence requirements, see
[behavior-evaluation-cases.md](behavior-evaluation-cases.md). These case designs
are not execution results.

## Validation Record

When executing these scenarios, record the skill version/content identity,
scenario, tools actually used, observed actions, verdict, and limits in the
current authorized task record. Do not update this reference to imply unexecuted
live tests passed. Do not maintain a second global task-status cache here.

## Initial Authoring Assessment (2026-10-21)

Scope: six new personal-skill files only; existing skills, user/project rules,
repository contents, and system dependencies were not changed.

- File checks: UTF-8 without BOM, expected file set, resolved internal links,
  completed scaffold, metadata bounds, and fenced-block balance passed.
- Official `quick_validate.py`: unavailable because PyYAML was absent in checked
  existing Python environments; no dependency was installed. Dependency-free
  checks validated the exact plain-key/JSON-quoted YAML subset used here, not a
  general-purpose YAML parser or the official validator.
- Review: OCR Delegate rules obtained for all six files and applied by the
  authoring Agent as current-content document review; no Git-baseline or
  independent-review claim. No unresolved actionable finding remained.
- All 20 scenarios were manually walked through against the instructions for
  routing and gate consistency. They were not independently executed by another
  agent/model. Live fallback, forced-timeout, tool-authentication, and automatic
  skill-discovery behavior remain untested.

This assessment describes authoring evidence only; re-evaluate after changes.

## Refinement Scope (2026-10-21)

The follow-up refinement adds explicit step-completion gates and a reusable
evidence record, clarifies stack/project adaptation and strict OCR policy, and
covers output recovery, timeout lifecycle, and multi-batch coverage. The original
assessment above applies only to the initial six-file version. It is not proof
that the refined seven-file version or its eight additional scenarios was tested.

Refinement validation: the seven-file inventory, encoding, internal references,
metadata bounds, and authored YAML subset passed executable structural checks.
OCR Delegate rules were applied to the six changed documents as current-content
review; no unresolved actionable finding remained after clarifying batch attempts.
The 28 scenarios were manually checked for instruction consistency, not executed
as independent agent behavior tests. The skill now appears in this session's
available-skill inventory; automatic selection is still untested. PyYAML remains
unavailable, so the official validator and live fallback/timeout behavior remain
unverified. Existing rules, dependencies, and repository files were not modified.

## Missing-Skill Resolution Extension (2026-10-21)

Scope: entrypoint, routing protocol, and these ten additional acceptance scenarios.
No actual missing skill is being installed by this documentation change. The
prior 28-scenario assessment does not validate installation or the new protocol;
live consent, installation, host activation, and alternative-selection behavior
require separate authorized evaluation.

Extension checks: seven-file structure, UTF-8/no BOM, local references, fenced
blocks, and current frontmatter subset passed executable validation. OCR Delegate
rules were obtained and applied to the three changed documents as current-content
review; no unresolved actionable finding remained. The ten new scenarios were
manually checked against the instructions, not executed as installation/Agent
behavior tests. The official validator remains unavailable without PyYAML; no
dependencies, other skills, or project/global rules were installed or changed.
