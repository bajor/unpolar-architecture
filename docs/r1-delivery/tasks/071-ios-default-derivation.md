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

1. Implement the trim in the inference repository, as `decisions derive`,
   moved from the training repository on 2026-12-06 ([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md)), as a reproducible step
   outside the app: the rule of 8.10 over the primary's tokenizer and its tied
   Q8_0 embedding rows, with the trimmed tokenizer and the derivation record it
   writes.
2. Produce `pico-t` from stock pico and record its digests, kept-token count,
   kept merges and cut-off, matching the measured reference: 40,000 tokens,
   39,433 merges, 575,619,136 bytes.
3. Report two MODEL-05 numbers with the artifact: the difference on identical
   token pieces, which must be within tolerance, and the divergence over the
   fixture corpus as each model tokenizes it, which is reported for the owner's
   decision.

## Verification and evidence

MODEL-05 and TOK-01 on the exact tuple, run by `decisions check` from the inference tag the lock pins. **[measured, M-2026-11-24]** Expect 0.000e+00 on identical pieces and up to 0.320 in Polish and 0.384 in English over realistic prompts; a different result means the trim changed and must be explained.

## Stop conditions

Do not present the corpus divergence as within tolerance, and do not train anything here. If the artifact misses the iPhone budgets, stop: a distilled student needs a product-owner decision.

## Acceptance

`pico-t` is reproducible from published weights with a derivation record, and both MODEL-05 numbers ship with it.
