---
type: ADR
status: Proposed
---
# ADR-0027: Free app, open source except the Premium service

## Context

Section 2.1 said the entire codebase, including the future managed training
backend, would be open source. On 2026-11-11 the product owner set three
rules: the application is free at all times and a user can use it without
ever paying; only Premium (managed fine-tuning and adjustment to the user's
needs) is paid; and all code is open source except the Premium features, so
the paid service cannot be copied and exploited. Users must be able to
fine-tune models themselves and import them.

## Decision

**[design choice]**

- The public monorepo `et/unpolar/unpolar` stays Apache-2.0 and contains
  everything the free product needs: the app, the extension, inference, the
  training and derivation tools users run themselves, model import and the
  future Premium client screens (consent, upload, download).
- A private repository `et/unpolar/unpolar-premium` holds the Premium service:
  ingest, orchestration, managed compute, delivery and billing. It runs the
  open training and derivation pipeline pinned by tag; it adds no model
  capability that self-hosting lacks.
- Premium access is checked by the service against the App Store purchase,
  never by hiding client code, so an open client cannot unlock it.
- Nothing outside the Premium client reads a purchase or entitlement.

## Consequences

- REQ-FREE, REQ-OPEN-SOURCE and REQ-USER-MODELS in section 2. Gates FREE-01
  and OSS-01 in section 20.
- Premium is the only exception to the one-repository rule
  ([ADR-0019](0019-product-monorepo.md)); it depends on the public pipeline,
  never the reverse.
- A user whose device runs unpolar poorly has lost no money, because the app
  is free.
- Premium is a digital service used in the app, so it is sold through Apple's
  in-app purchase **[assumption: App Review guideline 3.1.1 applies]**.

## Verification

FREE-01, OSS-01 and MODEL-03 in [section 20](../20-enforcement.md); SMK-01
journeys run on a fresh install with no purchase.
