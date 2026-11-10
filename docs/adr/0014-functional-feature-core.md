---
type: ADR
status: Proposed
would_supersede: "0001,0005"
---
# ADR-0014: Feature colocation and pure immutable domain

## Context

AI-generated global stores/services scatter feature ownership and make hidden
state/effects difficult to audit. The user explicitly requires functional style,
pure functions, no hidden state, property tests and mutation checks.

Evidence: [research snapshot](../research/0001-verification-tooling.md).

## Decision

**[design choice]** Each feature owns exactly one directory containing all specific logic/UI/state
transitions/adapters/contracts/tests/fixtures. Domain functions use immutable
validated values and explicit state/command inputs. Effects are typed data;
scoped shell owners execute them after current authorization/generation checks.

## Consequences

Restricted language subsets and compiler-resolved AST checks add tooling work,
but prevent implicit state/effect coupling. Runtime persistence and UI still need
explicit owners; a blanket claim that the entire app has no state is rejected.
No effect monad framework or type-level machinery without an invariant benefit.

## Verification

Specification: [owned architecture section](../27-functional-core-verification.md).
Required fitness functions: OWN-01, DEP-01, PURE-01, PROP-01 and MUT-01; see the
[authoritative matrix](../20-enforcement-matrix.md) for exact IDs/commands.
Acceptance includes passing baseline and meaningful deliberate violation, current
source/policy evidence, independent review and the relevant
[infrastructure PRs](../25-infrastructure-roadmap.md). This proposed decision is
not evidence that those checks are implemented or its supersession ratified.
