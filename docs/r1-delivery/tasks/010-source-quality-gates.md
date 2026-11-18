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
- [Zero-comment policy](../../20-enforcement.md#205-zero-comment-rule-cmt-01)
- [Pure subset](../../27-functional-core-verification.md#272-compiler-and-syntax-aware-enforcement)

## Deliver

1. Add maintained formatting/lint commands for source currently present and explicit
   introduction points for later Swift/TypeScript targets. Pin parser grammars.
2. Implement SIZE-01 and CMT-01 using syntax-aware checks and the documented exact
   metadata exceptions. Preserve upstream legal notices and vendored source.
3. Reject suppressions, unsupported first-party source and unresolved parse cases.
   Wire the actual checks into `make check-fast`; do not return success for stubs.
4. Own `tools/repo check-graph` (DEP-01), including current tooling imports, declared
   edges, forbidden layers and cycles; qualify supported source forms with fixtures.
   Implement FREE-01's StoreKit/Premium banned imports/APIs there, not in a second
   scanner. Tasks 017/019 add real SwiftPM/TypeScript metadata before those targets
   merge. Split implementation by language if needed to meet the review budget.

## Verification and evidence

Seed a comment, a 1,001-line file, an inline disable and malformed source. Also
verify allowed literal URLs/comment-like strings do not fail. Keep fixtures small
and audit new tests for redundant checks.
Seed StoreKit and a Premium API dependency; FREE-01 rejects both without relying
only on a textual policy. Positive fixtures still compile without purchases.

## Stop conditions

Do not add broad exceptions or weaken warnings. If a language's selected parser
cannot establish the rule, report qualification work instead of skipping it.

## Acceptance

Source-policy violations fail the maintained entry point with file and rule ID,
while legitimate literals and required upstream notices remain accepted.
