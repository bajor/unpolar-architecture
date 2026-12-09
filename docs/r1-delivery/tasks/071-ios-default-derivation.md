---
id: "071"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["072-bdd"]
status: Planned
---
# 071. Produce the iOS default and report its divergence

**[design choice]** The iOS default is a conversion of the Mac model's published weights, and how far its answers move is reported rather than assumed.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [One training, derived iOS model](../../08-ml-architecture.md#810-one-training-derived-ios-model)
- [MODEL-05 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [M-2026-11-24](../../measurements/2026-11-24-decision-runtime-spike/index.md)

## Deliver

1. Implement the Polish+English balanced vocabulary trim in this repository
   (`et/unpolar/unpolar-inference`, `decisions derive`, moved from the
   training repository on 2026-12-06 by
   [ADR-0055](../../adr/0055-inference-only-until-dss-2027.md) and refined by
   [ADR-0064](../../adr/0064-architecture-review-hardening.md)): preserve
   high-frequency Polish subwords alongside English instead of raw global
   BPE merge rank, slice Q8_0 embedding rows, and write the trimmed tokenizer
   and derivation record. Stock R1 `pico-t` carries its primary's stock
   calibration temperatures (no refit corpus in R1).
2. Produce `pico-t` from stock pico and record its digests, kept-token count,
   kept merges and cut-off, matching the measured reference: 40,000 tokens,
   39,433 merges, 575,619,136 bytes.
3. Report two MODEL-05 numbers with the artifact: the difference on identical
   token pieces, which must be within tolerance, and the divergence over the
   fixture corpus as each model tokenizes it, which is reported for the owner's
   decision.

## Verification and evidence

MODEL-05 and TOK-01 on the exact tuple, run directly by `decisions check` in
this repository. **[measured baseline, M-2026-11-24]** Expect 0.000e+00 on
identical pieces; measure and report the reduced Polish/English corpus
divergence achieved by the Polish+English balanced selection against the
earlier 0.320 (Polish) / 0.384 (English) global-rank baseline.

## Stop conditions

Do not present the corpus divergence as within tolerance, and do not train anything here. If the artifact misses the iPhone budgets, stop: a distilled student needs a product-owner decision.

## Acceptance

`pico-t` is reproducible from published weights with a derivation record, and both MODEL-05 numbers ship with it.
