# CI Failure Triage

Use this reference for a failed build, test, package, or image publication job.

1. Pin the run, attempt, commit, job, and first failing command. Read earlier setup and build output for causal evidence. Separate cleanup, retry, and artifact-upload errors from the first actionable failure.
2. Reconstruct the actual runner context from workflow and job evidence: operating system, shell, working directory, tool versions, lockfiles, test runner, and cache or image inputs. For image publication, distinguish artifact build, local tagging, registry authentication, and push. Registry reachability only covers connectivity.
3. Reproduce the closest authorized step and record environmental differences. For frontend failures, verify which runner collected the file, module and URL handling, and timing or state shared across tests. Preserve coverage when changing test routing. For backend failures, distinguish compile, test, package and integration profiles.
4. Verify the original symptom and related coverage. Separately record local results, matching-runner results, and the outcome of the target CI attempt. Use the project's authorization for remote reruns and pipeline changes.
