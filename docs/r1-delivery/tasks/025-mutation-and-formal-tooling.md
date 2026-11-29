---
id: "025"
trail: C
repository: et/unpolar/unpolar
depends_on: ["023-bdd"]
status: Planned
---
# 025. Qualify mutation and formal-check tooling

**[design choice]** Use maintained verification tools and report their actual limits.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Mutation policy](../../27-functional-core-verification.md#274-mandatory-mutation-testing)
- [Formal checks](../../23-feature-maps-and-formal-verification.md#233-formal-checks-form-01)
- [Failure qualification](../../27-functional-core-verification.md#276-deliberate-failure-acceptance-and-unresolved-work)

## Deliver

1. Qualify pinned Stryker and Swift muter behavior on small nonempty fixture targets.
   Preserve the explicit Swift qualification/nightly policy; do not remove MUT-01.
2. Qualify the selected maintained formal checker with a bounded local state-machine
   fixture and a real counterexample. Do not build a custom checker or runner.
3. Record tool versions, replay artifacts, invalid mutants, worker failures and
   proof bounds. Training-language mutation is not introduced for a nonexistent R1 feature.
4. Integrate the qualified MUT-01 and FORM-01 runners into generated CI and nightly
   selection, with nonempty real target/model registration and correct failure
   propagation. Follow Swift's documented qualification policy, not a success stub.

## Verification and evidence

Show a meaningful behavioral mutant is detected by its assertion, a compile-invalid
mutant is not counted as killed, and a timeout makes required validation nonpassing.
Zero explored formal states must fail. These canaries do not prove future capture code.
Run the actual generated jobs on these canaries; removing an applicable step fails
GEN-01. Tasks 033/036 register and execute their real local-capture models afterward.

## Stop conditions

Unsupported required tooling needs the architecture's explicit qualification outcome,
not an unapproved exception, weakened threshold or homegrown substitute.

## Acceptance

The selected verification tools have reproducible success/failure evidence and can
check the real local-capture model introduced with task 033.
