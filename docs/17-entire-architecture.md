---
type: Architecture View
status: Proposed
---
# 17. Entire provenance and verification evidence

**[design choice]** Entire records intent, checkpoints, Trails and review. It is
provenance, not proof of software correctness. Only executed Buildkite checks
and recorded observations satisfy verification requirements.

## Settings to preserve

Capture is enabled for the agent harnesses in use; checkpoint push is manual.
Check the current state with `entire status --json` instead of trusting a copy
here. Do not change capture, push or auth settings without the user. A public
code origin is not a private checkpoint store: before anyone pushes checkpoints,
an owner confirms where they go and who can read them.

## Requirement-to-merge chain

```text
Legend: --> traceable reference, not proof of correctness

[requirement] --> [contract] --> [feature implementation + local map/skill]
                                      |
                          [executed Buildkite checks]
                                      |
                 [Buildkite artifacts: xcresult, perf results, traces]
                                      |
                         [independent review + findings]
                                      |
                     [current-revision human merge decision]
```

Every feature change links its REQ IDs, the Buildkite build for its head
commit, perf or debugging artifacts where applicable, review findings and the
human merge decision. CI uses synthetic fixtures only, so artifacts hold no
user content.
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
model/runtime change invalidate cached classifications? Can a green pipeline omit a required
job or replay stale results? Evaluations return file/line, violated rule, concrete
failure and fix/evidence request. They are advisory supplements to deterministic
mandatory gates, not a replacement for them.

Buildkite integration and its preview limits are in
[section 24.7](24-buildkite-automation.md#247-entire-integration).

**Acceptance:** an independent reviewer can follow every required artifact and
verify executed outcomes for the exact candidate. Missing evidence, inaccessible
results, stale findings or disabled mandatory gates prevent readiness. Planned
privacy/gate configuration is clearly distinguished from the observed snapshot.
