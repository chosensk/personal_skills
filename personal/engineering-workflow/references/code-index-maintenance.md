# CodeGraph And Understand Anything Index Maintenance

Use when the task is to maintain the indexes themselves. Handle each requested
repository and tool separately.

For a read-only diagnosis, inspect status, metadata, the graph and representative
queries. Synchronize, rebuild or save an index only within the authorized update
scope.

1. Identify the explicit repository root, current commit, staged, unstaged and
   untracked changes, tool and parser versions, index location and exclusions.
   Record whether the intended snapshot is a commit or the current worktree.
   Resolve the installed tool's supported operations through its help or schema.
2. For CodeGraph, choose incremental synchronization when the tool supports the
   existing index and the pending changes. If the parser version or index format
   requires a full rebuild, confirm that scope, keep a recoverable copy of the
   current index, and use the supported rebuild path. Inspect final status for
   pending files and parser errors. Query representative symbols in each repo,
   including a known changed or untracked symbol when the requested snapshot
   includes it and the tool supports indexing it.
3. For Understand Anything (UA), compare graph metadata and analyzed revision with
   the intended snapshot. Use the installed incremental planner to determine
   whether to skip, update a subset or run full semantic analysis. A successful
   plan is preparation. Verify that analysis and saving completed, the new
   metadata identifies the correct snapshot, and representative coverage matches
   current source. Check graph structure separately.
4. If a commit-based UA validator cannot accept relevant worktree edits, retain
   the last valid graph, mark its freshness, and report the uncovered changes.
   When full analysis is required but cannot complete, keep the previous graph
   available and record the specific missing stage. Preserve user changes and
   obtain applicable authorization for hooks, changed exclusions, new model data
   transfers and other side effects.

Report the intended and actual snapshot, method, status checks and symbol
lookups for every tool/repository pair. A valid graph file can still describe an
older commit. Completion for one tool covers only that tool.
