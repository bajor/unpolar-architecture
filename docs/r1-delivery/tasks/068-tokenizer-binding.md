---
id: "068"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["067"]
status: Planned
---
# 068. Bind one tokenizer to each model tuple

**[design choice]** A model is trained, derived and run with one tokenizer, so the tuple names it and nothing else is accepted.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [TOK-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [One tokenizer per tuple](../../30-inference-placement.md#302-shared-design)

## Deliver

1. Make the tokenizer files named in the tuple the only tokenizer used with that
   model, in validation, on the host and on the device, by bytes and digest.
2. Add the parity check: llama.cpp's token IDs in Swift equal the Hugging Face
   tokenizer's in Python for stock `pico` (fetched via `069`'s read-only
   `fetch-model`) and fixture tokenizers over the fixture corpus (task 071
   re-runs this same check on `pico-t` once derived), and every format-2 option
   code is one token of it.
3. Reject a tuple whose tokenizer bytes do not match the manifest digest.
4. Expose a lightweight pure-Swift BPE prompt-token counter API on `DecisionKit`
   reading `tokenizer.json` / mapped vocabulary (zero GGUF weights file required
   and zero Metal shader initialization, verified 1:1 against `llama.cpp` by
   `TOK-01`, so `swift test` and headless `macos-26-medium` succeed without GPU)
   so the app's `PromptFitPort` (tasks 072a, 073 and 074) can compute exact rendered
   format-2 token overhead and post-token allowance for live editor counters
   and mandatory filter-save validation ([ADR-0064](../../adr/0064-architecture-review-hardening.md)
   decision 6).

## Verification and evidence

TOK-01: a seeded change of one vocabulary entry or one ID fails both the Swift and the Python side. **[measured, M-2026-11-24]** The parity held for pico and for `pico-t` on the Mac and the floor iPad, so the check is expected to pass on the first run; investigate rather than relax it if it does not.

## Stop conditions

Do not ship a model whose tokenizer is resolved by name, path or search order rather than by digest.

## Acceptance

Every shipped tuple names its tokenizer by digest, and the two implementations agree token for token.
