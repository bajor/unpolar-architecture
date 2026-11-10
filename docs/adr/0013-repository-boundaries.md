---
type: ADR
status: Proposed
would_supersede: ["0002"]
---
# ADR-0013: Repository boundaries and independent releases

## Context

As inventoried on 2026-11-10 UTC, only the architecture repository exists in the unpolar Entire project.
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
remains historical in the [reference draft](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/1);
proposed supersession takes effect only after human architectural approval.
