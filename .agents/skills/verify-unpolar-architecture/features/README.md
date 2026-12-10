# Verification features: unpolar-architecture

Feature map for [`verify-unpolar-architecture`](../SKILL.md). Each file documents
one independent verification domain, its invariants, how to drive it, and its
known failure modes.

## Feature index

| Feature | Verifier command | Covers |
|---|---|---|
| [links-and-anchors.md](links-and-anchors.md) | `verify_architecture.py links` | Relative links, `#anchor` slugs, line limits, no Mermaid, `text` width <= 80 cols |
| [specs-and-reqs.md](specs-and-reqs.md) | `verify_architecture.py specs` | JSON/YAML parsing under `docs/specs/`, `REQ-*` completeness against `docs/02` |
| [r1-backlog-dag.md](r1-backlog-dag.md) | `verify_architecture.py dag` | Acyclic R1 DAG, valid statuses, inline `-bdd` coverage, topological README order |
| [adr-coherence-and-walls.md](adr-coherence-and-walls.md) | `verify_architecture.py r1-walls` | Gate alignment, budget/schema limits, disjoint module ownership, no R1 walls |
