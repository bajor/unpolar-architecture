---
type: Issue
id: "BYOM-06"
trail: BYOM
repository: github.com/bajor/unpolar-inference
depends_on: ["BYOM-02"]
status: Deferred
release: R2
---
# BYOM-06. Dense-only admission: refuse mixture-of-experts (MoE) models

**[user requirement, 2026-12-24 UTC]** From R2 the engine imports and runs
only dense models
([ADR-0082](../../adr/0082-dense-models-only-no-moe.md), criterion class 8
of [section 36.2](../../36-custom-model-verification-and-import.md#362-hard-qualification-criteria-unpolar-performance-unpolar-inference-unpolar)).
This card adds the refusal to the engine's static admission, its operator
allowlist and its qualification CLI, so no MoE model reaches `mmap`, the
Static Arena or the device probe.

## Read first

- [ADR-0082](../../adr/0082-dense-models-only-no-moe.md): the three MoE
  signals and why MoE is refused (no `mmap` saving on a prefill workload,
  caps on total bytes, scattered page faults, arena planning, determinism,
  engine and training scope)
- [BYOM-02](BYOM-02-generalized-decision-contract-and-cli.md):
  `StaticAdmissionValidator` and `decisions qualify`, which this card extends
- [MODEL-03 and MODEL-08](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. In `unpolar-admission`, make `StaticAdmissionValidator` refuse a GGUF with
   reason code `model.architecture.moe` when any one of these holds, reading
   only the GGUF header and tensor index, before any weight is mapped:
   - its `general.architecture` is a family the pinned allowlist marks MoE
     (for example `qwen35moe`); the allowlist marks every family `dense` or
     `moe`, and an unmarked family is refused as unknown;
   - `<arch>.expert_count` or `<arch>.expert_used_count` is present and
     greater than 0;
   - a tensor name matches `blk.*.ffn_gate_inp` or `blk.*.ffn_*_exps`.
2. Remove `GGML_OP_MUL_MAT_ID` from the engine's operator allowlist, so a
   graph that needs it fails `BUILD-01`'s allowlist check.
3. Make `decisions qualify` print the reason code, the signal that matched
   and a pointer to ADR-0082, and pass the code to `DecisionKit` so the app
   shows a readable refusal reason (`BYOM-04`).
4. Raise `contract/VERSION` MAJOR for the new refusal (`MODEL-08`) and mirror
   the rule in `docs/r2-model-requirements.md`.

## Verification and acceptance

- Seeded fixtures, one per signal: an MoE architecture name, an
  `expert_count` key on a dense-named architecture, and expert tensors with
  neither of the other two signals. Each alone is refused with
  `model.architecture.moe` by `StaticAdmissionValidator` and by
  `decisions qualify`, and no weight page is mapped (test asserts no `mmap`
  of the tensor data region).
- A dense fixture of the same file size passes this check.
- An `expert_count = 0` key on a dense model is not refused.
- `make check` passes; `cargo xtask check-formal --fast` covers the new GGUF
  header and tensor-name parsing (`FORM-02`).

## Stop conditions

Stop and report if a family the R2 allowlist needs mixes dense and expert
layers in a way the three signals cannot tell apart; that needs an owner
decision, not a widened rule.
