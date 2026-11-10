---
type: Architecture View
status: Proposed
---
# 17. Entire provenance and verification evidence

**[design choice]** Entire records intent, checkpoints, Trails and review. It is
provenance, not proof of software correctness. Only executed trusted checks and
recorded observations can satisfy verification requirements.

## Observed state versus desired policy

**[verified, snapshot 2026-11-09 UTC]** The existing
[architecture change](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/1)
is on architecture-blueprint-v1. Installed Entire is
0.12.3-nightly.202610310614.54b6a5cac. Capture is enabled for Claude Code, Codex,
OpenCode and Pi; automatic checkpoint push is disabled and push policy is manual.
Status reports checkpoint sync remote as default origin, not a verified separate
private checkpoint remote. Keep these settings unchanged in this task.

The same Trail snapshot reports no CI runs and disabled/skipped approval,
findings and freshness gates, despite mergeable=true. That is an unprotected draft,
not operational verification. Shared infrastructure worktrees report capture
not enabled; authentication and capture are separate. No setup command was run.

**[design choice]** Keep transcripts private and publication manual. A public code
origin does not establish private checkpoint storage. Before anyone publishes a
checkpoint, an authorized owner must verify actual destination/access policy;
this documentation does not claim that privacy setup is installed.

## Requirement-to-merge chain

```text
Legend: --> traceable reference, not proof of correctness

[requirement] --> [contract] --> [feature implementation + local map/skill]
                                      |
                          [executed Buildkite checks]
                                      |
                   [signed evidence + debugging/performance artifacts]
                                      |
                         [independent review + findings]
                                      |
                     [current-revision human merge decision]
```

```mermaid
flowchart LR
  R[Requirement] --> C[Contract]
  C --> F[Feature and local map]
  F --> V[Executed Buildkite verification]
  V --> E[Signed evidence manifest]
  E --> I[Independent review]
  I --> M[Merge decision]
```

Every feature change links stable requirement/contract/feature/scenario IDs,
source/base revisions, verification-skill/lock versions, CI run and evidence
manifest, debugging/profile artifacts where applicable, review findings and the
human decision. Keep evidence access-controlled and redact sensitive inputs.
An Entire checkpoint ID or transcript contains development history, not a test pass.

## Operational workflow

1. Inspect git status/remotes, `entire agent-help` and `entire status --json`.
   Read installed help before unfamiliar operations; do not change setup/auth.
2. Retrieve relevant recorded intent with scoped search and Graph. Cloud search
   may lack private/unuploaded history; report missing coverage explicitly.
3. Reuse the current project Trail for this architecture intent. Cross-repository
   work uses separate branch changes; hosted GitHub infrastructure keeps GitHub
   PRs and may be linked by provenance without changing its canonical origin.
4. After verified local edits, present the actual diff and obtain required commit
   confirmation. Commits capture the session automatically; no manual checkpoint
   creation or automatic transcript push is authorized.
5. Publish confirmed commits using the host's workflow, update the Trail description
   without losing product requirements, and provide the full change/PR URLs.
6. Review the exact published revision independently. Post machine feedback as
   findings, not comments. Resolve only after a verified fix is pushed; do not
   close an iOS feasibility finding merely by writing a future experiment.
7. Inspect current host gates and exact candidate evidence. No merges are performed
   in this task. Future authorized merges must use supported host operations,
   required gates and the repository's no-merge-commit/no-squash policy.

## Supplementary evaluations

Architecture/contract/test-quality/security reviewers inspect concrete changed
source and evidence. Suggested questions: Can an alias evade ownership? Can a
changed map redefine expected behavior? Were tests/proof bounds weakened? Does a
model/runtime change invalidate calibration? Can a green pipeline omit a required
job or replay stale results? Evaluations return file/line, violated rule, concrete
failure and fix/evidence request. They are advisory supplements to deterministic
mandatory gates, not a replacement for them.

Native Buildkite integration and its preview/provider limitations are specified
in [section 24](24-buildkite-automation.md). Configure actual reported required
check identities and demonstrate missing/wrong-revision denial. Do not infer
atomic merge safety or non-bypass authority from a dry run or green UI.

**Acceptance:** an independent reviewer can follow every required artifact and
verify executed outcomes for the exact candidate. Missing evidence, inaccessible
results, stale findings or disabled mandatory gates prevent readiness. Planned
privacy/gate configuration is clearly distinguished from the observed snapshot.
