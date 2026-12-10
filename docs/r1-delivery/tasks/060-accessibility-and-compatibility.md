---
id: "060"
trail: H
repository: et/unpolar/unpolar
depends_on: ["079"]
status: Planned
---
# 060. Complete accessibility and compatibility verification

**[design choice]** Verify usable behavior across the declared platform matrix.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Compatibility matrix](../../22-apple-verification.md#224-compatibility-matrix-and-performance-decisions)
- [Site resilience](../../06-plugin-architecture.md#compatibility-and-resilience)
- [Data visibility](../../31-privacy-consent-and-legal-notices.md#317-collected-data-see-remove-and-count)

## Deliver

1. Run the declared minimum/current OS and Safari combinations, required
   `floor-mobile` (iPad or iPhone orientations, [ADR-0065](../../adr/0065-single-mobile-floor-device.md))
   and native `floor-mac` cases with recorded supported destinations.
2. Verify VoiceOver, keyboard operation, text scaling, English and Polish
   locales and Polish/Unicode content handling across agreement, onboarding/Safari
   setup, popup, site/decision settings, local reset, and the R1 inference
   scope: a dimmed item, its covering filter and question name and its reveal
   action, the filter editor (including character/post-token counters and
   threshold/limit help buttons) and "Try it" on typed text. (Collection,
   model import/rollback and imported-site screens wait for R2+.)
3. Include permission denial/recovery, long content, error status and destructive
   confirmation, repairing the owning implementation rather than adding UI exceptions.

## Verification and evidence

Record observable navigation/action/result assertions and required human assistive
checks. Reuse earlier journeys where they already prove the case; add only missing
coverage. Screenshots support evidence but do not replace behavioral assertions.

## Stop conditions

Do not infer physical behavior from a simulator, introduce undeclared localization
requirements, or test incidental styling constants instead of user capability.

## Acceptance

Every required matrix row and accessible core action has actual evidence, including
denial/recovery paths, with missing rows explicitly blocking the applicable tier.
