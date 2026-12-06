---
id: "O04"
trail: O
repository: et/unpolar/unpolar-inference
depends_on: ["O01"]
status: Planned
week: "T08, 2027-01-25"
---
# O04. Account for the peak in the real handler, step by step

**Question.** Where do the 118.9 MB of the feasibility run go in the Safari
extension handler, and which entries could give margin back?

## Read first

- [Section 29.4](../../29-device-performance.md#294-memory-ledger-and-weight-mapping): the ledger, 121.8 MB of which 115.8 MB engine
- [Experiment 33.4](../../33-r1-experiments.md#334-the-engine-in-a-safari-extension-handler): the handler was never measured with `pico-t`
- [`llama-memory-hybrid.cpp` at `b12110`](https://github.com/ggml-org/llama.cpp/blob/b12110/src/llama-memory-hybrid.cpp): the KV cache of 6 layers beside the recurrent state of 18

## Predict

The ledger's entries: recurrent state 40.4, vocabulary 14.7, KV cache 12.6,
allocator 10.0, compute buffer 9.9, Accelerate scratch 26.9 transient. Predict
the handler's extra over the app process of M-2026-11-27.

## Deliver

1. The footprint after each step in the handler (idle, tokenizer, model map,
   context, first micro-batch, end of the item) and the kernel peak, three
   fresh processes.
2. Each step matched to a ledger entry; any unexplained amount named as such.
3. A ranked list of entries by margin they could free, each with the card
   that would test it (O07, O10, O11).

## Acceptance

A record that either confirms the ledger within the noise threshold or
corrects it, with the corrections proposed for `contract/profiles.yaml`.
