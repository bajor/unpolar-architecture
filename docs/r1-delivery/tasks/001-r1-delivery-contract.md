---
id: "001"
trail: A
repository: et/unpolar/unpolar
depends_on: ["P16-bdd"]
status: Planned
---
# 001. Define the executable R1 delivery contract

**[design choice]** Define what an agent must prove, without changing product intent.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap)
- [Gate applicability](../../20-enforcement.md#203-gate-catalog)
- [Module registry](../../05-monorepo.md#54-module-registry)

## Deliver

1. Map each delivered R1 requirement portion to its owner, observable acceptance
   case and existing gate. Keep requirement definitions only in docs/02.
2. Specify bootstrap gate introduction: a check precedes its consuming feature;
   partial foundation builds do not claim full R1 readiness. Final release checks
   require the complete R1 scope even when an omitted module would select no tests.
3. Reconcile the eight large bootstrap areas with this task decomposition. State
   which checks need real targets or physical canaries before they can run.
   Task P01 owns the first connected, protected foundation merge; task 013 extends
   and qualifies it, not its initial installation. Group P's verification
   gates already apply to this task's own changes.
4. Clarify R1-only UI states, defaults, performance cases and legal wording; full
   V1 examples must not cause export, training, collection, import or sync
   dependencies to enter R1, and R1's inference stays limited to the scheduled
   prebuilt defaults ([ADR-0034](../../adr/0034-inference-ships-in-r1.md), [ADR-0055](../../adr/0055-inference-only-until-dss-2027.md)).
5. Apply [ADR-0058](../../adr/0058-premium-collection-and-training.md):
   collection and fine-tuning, including minus/undo, are Premium only in R2
   or later. No kept card can build their public product implementation.
   The later [P2-01](../../r2-delivery/tasks/P2-01-premium-collection-boundary.md)
   owns the deferred cards' repository and dependency reconciliation.
6. Apply [ADR-0055](../../adr/0055-inference-only-until-dss-2027.md) to the kept cards before feature work: list, card by card, the
   steps and follow-up scenarios that build or verify deferred behavior
   (collection, redaction, imports, model import, sync) and mark them out of
   scope, and specify the state window that `DecisionKit` cuts with the
   active model's tokenizer
   ([section 30.5](../../30-inference-placement.md#305-filters-at-inference) item 2).

## Verification and evidence

- Check Markdown links, REQ references and every R1 acceptance-to-task mapping.
- Walk an early skeleton build and a final release through the selection policy;
  demonstrate why neither an empty suite nor a missing R1 capability can pass.
- Record unresolved decisions and measurement gates rather than guessed outcomes.

## Stop conditions

Do not invent requirements, interpret incomplete coverage as complete, or weaken
release enforcement to solve a bootstrap ordering problem.

## Acceptance

One coherent R1 contract identifies every obligation, task, gate and prerequisite,
with no R2 implementation required to reach R1, and with the inference scope of
group I kept separate from the collection contract.
