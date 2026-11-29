---
id: "057"
trail: H
repository: et/unpolar/unpolar
depends_on: ["085-bdd"]
status: Planned
---
# 057. Audit storage, diagnostics and privacy lifecycle

**[design choice]** Observe actual persistence and traffic, not configuration intent alone.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Sensitive data boundary](../../31-privacy-consent-and-legal-notices.md#sensitive-by-default)
- [Persistence/egress policy](../../09-data-architecture.md#persistence-and-egress-policy)
- [PRIV-01, PRIV-03 and SEC-01](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Audit actual app/extension files, database sidecars, temporary paths, logs,
   diagnostic attachments and backup flags through representative collection and
   removal, and through the R1 inference scope
   ([ADR-0034](../../adr/0034-inference-ships-in-r1.md)): filter editing and
   "Try it", model import, preparation, activation and rollback, prepared
   artifacts and their stamps, the in-flight marker, and imported site documents,
   and through iCloud sync ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)):
   the sync change state, its outbox and the configuration history.
   Filters, imported documents and the model choice are sensitive data (PRIV-03).
2. Exercise locked/unavailable protected storage and failure paths. Verify no
   fallback location or crash/error description contains selected or candidate
   text, a filter question or a probability.
3. Observe product-originated network traffic separately from normal website loading.
   Include agreement, settings, data listing, statistics and removal actions, the
   filter editor, and a model import from a URL, which is the only R1 download
   path (SEC-02). With sync on, product traffic reaches only the user's private
   CloudKit database and carries the sensitive fields as encrypted values; with
   sync off, it reaches no CloudKit endpoint (SEC-01, PRIV-03).

## Verification and evidence

Use recognizable synthetic text and approved privacy-safe observation tools on
required platforms. Report what was inspected and any unavailable backup/crash
observations; setting a flag is not proof of a full backup exclusion experiment.
Fix concrete leaks in their owner and rerun the affected full checks.

## Stop conditions

Do not upload traces containing text or private identifiers, label redacted text
anonymous, or infer no egress from the absence of a particular HTTP client API.

## Acceptance

Observed R1 storage, diagnostics and traffic respect the approved local protected
boundary for captures, filters, imported documents and models, with no
raw/unselected persistence, no browsing-data egress and no download other than a
user-started model import.
