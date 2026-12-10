# CodeGraph And GitNexus Index Maintenance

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
3. For GitNexus, run `gitnexus list` first: an unregistered `.gitnexus` folder is
   invisible to the MCP server, so queries return nothing. Read the `staleness`
   and `lastCommit` values returned by `status` or graph queries; re-analyze only
   when `behind` or `diverged`. An existing index can be registered without
   re-analysis with `gitnexus index <path>`.
4. `gitnexus analyze` is a heavy operation. Prefer `--index-only` to avoid writing
   integration files into the repository and `--skip-fts` when keyword search is
   not needed; confirm scope, exclusions and memory cost before a full run. Do
   not mix a commit-based snapshot with worktree edits: export the intended commit
   (for example `git archive`) and analyze that copy instead.

Report the intended and actual snapshot, method, status checks and symbol
lookups for every tool/repository pair. A valid graph file can still describe an
older commit. Completion for one tool covers only that tool.
