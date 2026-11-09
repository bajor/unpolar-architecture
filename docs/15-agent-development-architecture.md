# 15. Agent Development Architecture

All repositories are developed by AI coding agents (Codex, Claude Code, OpenCode,
Pi). This section defines the **shared** rules; per-repo `AGENTS.md` files
(section 16, `agents/`) add repo-specific scope.

## 15.1 Shared agent rules (every repo)

1. Read the repo's `README.md` and `AGENTS.md` before changing anything.
2. Understand module boundaries before editing.
3. Respect the repo's public contract; do not break consumers.
4. Do not change code outside the repo's ownership boundary.
5. Never silently modify a shared cross-repo contract (see §15.3).
6. Identify compatibility consequences before changing any public API.
7. Prefer simple, testable code; avoid speculative abstractions.
8. Minimize coupling; depend on `unpolar-contracts`, not on siblings'
   internals.
9. Preserve backward compatibility where required (contracts are SemVer).
10. Add tests for behavior you implement; do not mark untested behavior verified.
11. Document important architectural decisions and non-obvious trade-offs.
12. Do not add dependencies without justification (maintained, licensed, small
    tree).
13. Preserve privacy and local-first behavior; never weaken a trust boundary
    (docs/03).
14. Never upload user data or credentials to development tools or transcripts.
15. Use named arguments where the language and API make them appropriate.

### Rules that reduce review load on AI-generated code

- Small, coherent changes with one purpose per commit/Trail change.
- State intent explicitly (what changed, why, what could break).
- Separate behavior changes from refactoring (different commits).
- Minimal unrelated changes; every changed line traces to the task.
- Tests express expected behavior; a concise risk summary accompanies the change.
- Traceability: link the change to the requirement/section it satisfies.

## 15.2 Ownership map

| Concern | Owning repo | Agents elsewhere may |
|---|---|---|
| Shared schemas + taxonomy | `unpolar-contracts` | read + depend; never edit here from another repo |
| App modules, policy, sync, inference host | `unpolar` | consume contracts + plugins |
| Plugin SDK + site modules | `unpolar-plugins` | consume contracts; implement `SitePlugin` |
| Training pipeline + datasheet + cards | `unpolar-training` | consume contracts |
| Architecture + AGENTS templates | `unpolar-architecture` | reference only |

## 15.3 Cross-repository contract-change protocol

A contract change may touch `unpolar-contracts` plus the app, plugins, and
training repos at once. The protocol keeps repos independent while making the change
reviewable as one unit (via one Entire **project Trail**; docs/17):

```text
Legend: [ ] repo change (a branch)   --> ordering

  1. [contracts]  propose the change: additive (minor) or breaking (major)
        |
        v
  2. open ONE project Trail; add a change (branch) per affected repo:
        [contracts] + [unpolar] + [unpolar-plugins] + [training]
        |
        v
  3. additive?  -> consumers adopt at leisure (old payloads still parse)
     breaking?  -> all consumer changes land together; bump major; migrate
        |
        v
  4. review (contract-compatibility + boundary agents); merge contracts first,
     then consumers; release per repo with pinned versions
```

```mermaid
flowchart TB
  P[Propose contract change\nin unpolar-contracts] --> T[One project Trail\nspanning repos]
  T --> C1[change: contracts]
  T --> C2[change: unpolar]
  T --> C3[change: unpolar-plugins]
  T --> C4[change: unpolar-training]
  C1 --> R{additive or breaking?}
  R -->|additive minor| A1[consumers adopt later]
  R -->|breaking major| A2[land together + migrate]
  A1 --> M[merge contracts first, then consumers]
  A2 --> M
```

**Rule:** no repo merges a change that assumes a contract version not yet released
by `unpolar-contracts`. Additive-first is strongly preferred; breaking
changes are batched and rare (docs/07 stability tiers).

## 15.4 Definition of done (shared)

A change is done when: it satisfies the stated requirement; it stays inside the
repo's ownership boundary; contracts it touches are versioned correctly; tests for
new behavior pass; docs/ADRs updated if a decision changed; privacy/local-first
invariants hold; the Trail has the intent, risk summary, and review findings
addressed or justified (docs/17). Per-repo `AGENTS.md` files add specifics.
