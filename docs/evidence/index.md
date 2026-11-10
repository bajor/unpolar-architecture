# Local evidence index

These are bounded unsigned local checks, not production Buildkite attestations.
Source review and executed artifact checks do not establish native execution,
protected admission, harness discovery or fleet rollout.

- [Current source/check record](local-validation.json), with file digests and executed/unexecuted scopes.
- [Current publication identities/reviews/hosted states](publications.json).
- [Current twelve-package audit](skill-packages-validation.json), including raw metadata-validator incompatibilities and rejected tampering.
- [Current request-adapter tests](buildkite-request-tests.txt): ShellCheck and 48 Bats tests.
- [Documentation check output](document-checks.json): links/frontmatter/fences/width/schema/rule checks; no graphical render.
- [Historical prepublication snapshot](prepublication-validation.json): earlier source digests and outcomes, not current-head evidence.
- [Historical first adapter tests](buildkite-local-tests.txt): 49 tests for the superseded adapter.
- [Historical Apple metadata audit](apple-skill-validation.json): before the top-level compatibility correction; not current raw-validator success.
- [Historical pstack audit](pstack-local-validation.txt): original metadata projection and scope.

The reproducible generic byte checker is committed in tools-configs PR #88;
its exact source/command is recorded in each package's provenance. A local
worktree record cannot authenticate its own provenance or replace protected CI.
