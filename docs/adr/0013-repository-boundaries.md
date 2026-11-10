---
type: ADR
status: Proposed
supersedes: "0002 (historical reference draft)"
---
# ADR-0013: Repository boundaries and independent releases

## Context

Only the architecture repository currently exists in the unpolar Entire project.
The earlier draft proposed separate contracts/plugins/training/collection repos
without existing consumers that require that split. The user selected existing
shared skill and Buildkite repositories. Independent releases do not require
independent source repositories.

## Decision

**[design choice]** Use one future product monorepo, unpolar, with isolated feature
and package boundaries. Keep this architecture repository, generic skills in
bajor/tools-configs and shared CI in bajor/buildkite-pipelines. Version/release app,
browser, trainer, contract and model artifacts independently.

## Consequences and verification

Reduce cross-repository coordination while requiring complete source/build graph
checks and isolated worker/signing authority. Trainer dependencies and private
training data cannot enter the Apple app. No additional product repo is created
by this decision. The [foundation](../architecture-foundation.md) defines ownership,
prospective commands/gates and deliberate-failure acceptance. The prior decision
remains historical in the reference draft; supersession awaits independent review.
