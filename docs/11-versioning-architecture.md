# 11. Versioning Architecture

All important state changes must be recoverable. The design uses the **simplest
mechanism that gives reliable history and rollback**: an **append-only event log
with periodic snapshots and content-addressed artifacts**. It is **not** Git, and
it is separate from Entire (which versions *development*, not the app's data).

## 11.1 Why append-only events + snapshots (not Git, not full event sourcing)

- **Append-only events** give natural history, offline capture, and idempotent
  sync (CloudKit-friendly). Feedback, category edits, policy edits, config edits,
  and model activations are all events.
- **Snapshots** (periodic materialized state) keep reads cheap and bound replay
  cost; a revision is "snapshot + events since".
- **Content-addressed artifacts** (datasets, model adapters) are referenced by
  hash, giving immutable identity and dataset→model traceability.
- Full event sourcing with projections everywhere would be over-engineering for a
  single-user, local-first app; implementing Git semantics would be worse
  (ADR-0009). We take the parts that pay off and skip the rest.

```text
Legend: E event (immutable), S snapshot, @hash content-addressed

  ... E E E  S@t1  E E E  S@t2  E E  (head)
                 ^                 ^
           revision r1        revision r2 = S@t2 + trailing events
  Dataset@hashD --trained--> ModelArtifact@hashM --activated by--> E(activate)
  revert = append E(restore -> r1); never rewrite history
```

```mermaid
flowchart LR
  E1[event] --> E2[event] --> S1[(snapshot t1)] --> E3[event] --> S2[(snapshot t2)]
  S2 --> HEAD[head]
  D["Dataset@hashD"] -->|trained from| M["ModelArtifact@hashM"]
  M -->|activate event| S2
  REV[revert = append restore event] -.-> HEAD
```

## 11.2 What is versioned

| State | Mechanism | Revert |
|---|---|---|
| User feedback | append-only events (supersede to update/revoke) | append restore |
| Filter policies | versioned records | restore prior revision |
| Category definitions | versioned; merges/splits are explicit ops | restore prior revision |
| Configuration | versioned records | restore prior revision |
| Datasets | content-addressed revisions (collection windows) | immutable; pick a revision |
| Model artifacts | content-addressed (hash) + metadata | re-activate earlier artifact |
| Model activation history | append-only activation events | re-activate earlier |

## 11.3 Operations supported

- **Inspect** a revision; **compare** two revisions (diff of events/records);
  **revert** by appending a restore; **offline sync** (events queue and merge);
  **conflict resolution** (append-only ordering + deterministic record merge);
  **dataset→model traceability** (every model names its dataset revision and
  taxonomy version).

## 11.4 Dataset revisions as collection windows

A `Dataset` revision is a **collection window**: the feedback accumulated since the
last training round. V1: the user creates a revision implicitly by pressing Export.
Future Premium: a new window opens automatically after each trained model (docs/02
§2.4). The same revision concept serves both, so Premium needs no new versioning
machinery.

## 11.5 Relationship to Entire (kept separate)

Entire.com versions **development work** (checkpoints, Trails, sessions) and is a
workflow tool. The app's **data revisions** above are an application concern stored
in the user's own device + iCloud. The two never mix: Entire does not store user
data, and the app does not use Entire as a revision store (brief §14). docs/17
covers the Entire workflow.
