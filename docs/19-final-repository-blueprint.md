---
type: Architecture View
status: Proposed
---
# 19. Verification-first blueprint

**[design choice]** Product intent in section 2 remains authoritative: users choose
their own filter, starting model and optional personalization; minus/undo collect
examples; system labeling and quality gates precede training; inference stays
local and premium cloud services are excluded from V1.

| Repository | Responsibility | Reuse and enforcement |
|---|---|---|
| unpolar-architecture, existing Entire project | Requirements, decisions, architecture and exact bootstrap/acceptance specifications | Indexed docs; no product code; recorded provenance distinguished from proof |
| unpolar, future | All product features, contracts, Apple/browser targets, local training and app-specific verification | One owning directory per feature, pure immutable core, isolated effects and independently released packages |
| tools-configs, existing GitHub repo | Generic engineering skills | Pinned local payloads with attribution/integrity and demonstrated harness discovery; no app scenarios |
| buildkite-pipelines, existing GitHub repo | Reusable pipelines/checks, module/policy and evidence contracts | Per-repo pinned references/configuration; protected verifier/policy and complete job/evidence admission |

No separate contracts/plugins/collection/training repository is created. The
[product tree](05-repository-architecture.md) colocates each feature across its
languages and platforms; composition manifests and proven shared primitives are
the narrow exceptions. Swift, TypeScript and Python packages can release/build
independently. Signed Apple outputs exclude trainer dependencies and datasets.

```text
Legend: --> dependency/reference; execution is governed by protected CI

[architecture requirements/contracts] --> [unpolar feature roots]
[tools-configs generic skills] -------> [pinned local skill payloads]
[buildkite-pipelines modules] --------> [pinned repo pipeline reference]
                                            |
                                 [trusted verification + evidence]
                                            |
                              [independent review and merge authority]
```

```mermaid
flowchart TB
  A[Architecture requirements] --> P[Product feature roots]
  S[Generic skills] --> L[Pinned local skills]
  C[Shared CI modules] --> R[Repository reference]
  P --> V[Trusted verification and evidence]
  L --> V
  R --> V
  V --> H[Independent review and human decision]
```

[Section 20](20-enforcement-matrix.md) maps every mandatory rule to a mechanism,
command, CI gate, evidence and denial. [Section 27](27-functional-core-verification.md)
requires pure immutable domain functions, properties and meaningful mutations.
[Section 24](24-buildkite-automation.md) specifies reusable modules, event/scheduled
maintenance, native workers, evidence authenticity and hostile-green denial.
[Section 25](25-infrastructure-roadmap.md) owns PR order and permanent bootstrap.

**Actual status:** the complete architecture is a reference draft, its first
foundation unit is separately published, and nine infrastructure draft PRs are open. No product repository, protected verifier service, native build/profile,
formal proof, model evaluation or operational CI admission has been demonstrated.
Final independent review and operational qualification remain outstanding; no PR was merged.
[The audit](26-audit-and-evidence.md) lists executed checks and limitations.

**Acceptance:** future repositories receive all applicable safeguards automatically;
features have one owner and substitutable contracts; CI rejects both real seeded
defects and attempts to weaken verification; reviewers can reproduce exact-source
evidence. Planned architecture and proven implementation are never conflated.
