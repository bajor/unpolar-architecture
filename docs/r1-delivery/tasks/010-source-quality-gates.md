---
id: "010"
trail: B
repository: et/unpolar/unpolar
depends_on: ["009"]
status: Planned
---
# 010. Add the basic source-quality gates

**[design choice]** Enforce the selected source policy with maintained tooling.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Static gates](../../20-enforcement.md#203-gate-catalog)
- [Pure subset](../../27-functional-core-verification.md#272-compiler-and-syntax-aware-enforcement)

## Deliver

1. Add maintained formatting/lint commands for source currently present and explicit
   introduction points for later Swift/TypeScript targets. Pin parser grammars.
2. Implement SIZE-01 over owned hand-written files. Mark vendored third-party
   files `linguist-vendored` and generated files `linguist-generated` in
   `.gitattributes`, and add `.gitattributes` to
   `tools/repo/protected-paths.yaml` (task 010a / CMT-01 was withdrawn by
   [ADR-0064](../../adr/0064-architecture-review-hardening.md) in favor of
   LINT-01 suppression bans).
3. Configure the linters to reject inline suppressions (`swiftlint:disable`,
   `eslint-disable`, `# noqa`, `# type: ignore`, `# pyright: ignore`; LINT-01)
   while permitting docstrings, `ponytail` markers and FFI safety notes, and
   add the PERF-05 hot-path lint rules (`sendNativeMessage` outside batching,
   `scroll` listeners where `IntersectionObserver` applies, `Data(contentsOf:)`
   on model paths, unbounded caches, `Timer` in extension). Wire the actual
   checks into `make check-fast`; do not return success for stubs.
4. Own `tools/repo check-graph` (DEP-01), including current tooling imports, declared
   edges, forbidden layers and cycles; qualify supported source forms with fixtures.
   Implement FREE-01's StoreKit/Premium banned imports/APIs there, not in a second
   scanner. Tasks 017/019 add real SwiftPM/TypeScript metadata before those targets
   merge. Split implementation by language if needed to meet the review budget.

## Verification and evidence

Seed a 1,001-line file, an inline disable and malformed source. Keep fixtures
small and audit new tests for redundant checks.
Seed StoreKit and a Premium API dependency; FREE-01 rejects both without relying
only on a textual policy. Positive fixtures still compile without purchases.

## Stop conditions

Do not add broad exceptions or weaken warnings. If a language's selected parser
cannot establish the rule, report qualification work instead of skipping it.

## Acceptance

Source-policy violations fail the maintained entry point with file and rule ID,
while vendored source and its upstream notices remain accepted.
