# unpolar architecture

Architecture blueprint and repository-governance plan for an open-source,
privacy-preserving system that reduces exposure to **polarizing, radicalizing,
propagandistic, and manipulative** online content on Safari (iPhone, iPad, Mac).

This repository is **documentation only**. It contains no application code. Its
job is to fix repository boundaries, module ownership, public contracts, plugin
extensibility, agent responsibilities, and the Entire.com workflow so that
independent AI coding agents can build the system across several repositories.

Licensed under **Apache-2.0** (code, model adapters, and taxonomy prompts across
the project use Apache-2.0; third-party datasets keep their upstream licenses).

> Scope note: this is an architecture and governance blueprint, **not** an
> implementation plan, backlog, or schedule. "V1" is the only buildable phase;
> "Premium" is a future placeholder shown for architectural context only.

---

## One-paragraph summary

A user browses YouTube, Reddit, or X in Safari. A site **plugin** extracts each
comment, the app runs a small on-device **basal** typed-decision model (Remigiusz
Kinas' open model, "jev type") that returns **calibrated probabilities** for a
**fixed 6-category rhetoric taxonomy**, a **policy engine** turns those scores
plus user preferences into a presentation instruction, and the plugin **dims**
(never removes) content that scores at the extreme end. Feedback (+/-) and
settings sync across the user's devices through **iCloud/CloudKit**. To improve
the model, the user presses **Export**, which sends the iCloud-aggregated dataset
to an **endpoint they control**; on that machine our open-source training repo
**deduplicates** the data, uses a larger **basal teacher** to label it, and runs
`basal-finetune` to produce a small **LoRA adapter** the user imports back into
the app. Everything runs **locally**; the optional future **Premium** service
only changes *where training happens*, never where inference happens, and only
after explicit opt-in.

---

## The five core decisions

1. **One typed-decision model family (basal), two roles.** A 1.5B student
   (`basal-2.0-mini`) runs on-device; an 11B teacher (`basal-2.0-max`) labels data
   on the self-hosted training server. Same artifact format, same taxonomy. See
   [docs/08](docs/08-ml-architecture.md).
2. **A fixed 6-category taxonomy, scored by intensity**, so only the radical end
   is dimmed and normal heated discussion is left alone. See
   [docs/08](docs/08-ml-architecture.md) and [docs/09](docs/09-data-architecture.md).
3. **Local-first, user-owned data.** iCloud/CloudKit aggregates state across the
   user's own devices; the training round-trip is an explicit, user-controlled
   export/import. See [docs/10](docs/10-critical-data-flows.md) and
   [docs/13](docs/13-adrs.md).
4. **A modular monolith with plugin boundaries**, split across 5 public repos
   under one Entire project, with stable contracts in their own repo. See
   [docs/05](docs/05-repository-architecture.md).
5. **Apache-2.0 everywhere**, with datasets kept under their upstream licenses and
   a public datasheet so anyone can see what the initial model was trained on. See
   [docs/14](docs/14-licensing-strategy.md).

---

## System context at a glance

Legend: `[ ]` component, `==>` runtime data flow, `-->` manual/offline transfer,
`(future)` not built in V1.

```text
                          +-------------------------------+
                          |            User               |
                          +---------------+---------------+
                                          | browses
                                          v
   +--------------------------------------------------------------------+
   |                     Safari (iPhone / iPad / Mac)                    |
   |   +-------------------+   +-------------------------------------+    |
   |   | Site plugin       |==>| unpolar app (native host)           |    |
   |   | (YT / Reddit / X) |   |  extraction -> inference -> policy   |    |
   |   +-------------------+<==|  on-device basal-2.0-mini (student)  |    |
   +--------------------------------------------------------------------+
                                          |
                 feedback + settings + metadata (no model binaries)
                                          v
                              +------------------------------+
                              |  iCloud / CloudKit           |  <== all the
                              |  private database            |  user's devices
                              +--------------+---------------+
                                             |
                              (1) explicit Export button
                                             v
            +------------------------------------------------------------+
            | User-controlled training server (unpolar-training)         |
            |  dedup -> basal-2.0-max (teacher) labels -> basal-finetune  |
            |  => versioned LoRA adapter artifact                        |
            +------------------------------------------------------------+
                                          |
                     (2) manual import of adapter (file / iCloud Drive / HF)
                                          v
                                  back to the app (validated, reversible)

   (future) Managed Premium training service -- same contracts, opt-in only
```

```mermaid
flowchart TB
  U[User] -->|browses| S[Safari iPhone/iPad/Mac]
  subgraph S[Safari]
    P[Site plugin YT/Reddit/X] <-->|content + presentation| A[unpolar app\non-device basal-2.0-mini]
  end
  A -->|feedback, settings, metadata| IC[(iCloud / CloudKit\nprivate DB)]
  IC -.->|sync| D2[User's other devices]
  A -->|1. explicit Export of\naggregated dataset| TS[User training server\nunpolar-training\ndedup + basal-2.0-max teacher\n+ basal-finetune]
  TS -->|2. manual import of\nLoRA adapter| A
  CL[Managed Premium service\nfuture, opt-in only]:::future -.->|same contracts| A
  classDef future stroke-dasharray: 5 5,stroke:#888,color:#888;
```

---

## Document map

| # | Section | File |
|---|---------|------|
| 1 | Executive Summary | [docs/01-executive-summary.md](docs/01-executive-summary.md) |
| 2 | Product & Business Architecture | [docs/02-product-business-architecture.md](docs/02-product-business-architecture.md) |
| 3 | System Context Diagram | [docs/03-system-context.md](docs/03-system-context.md) |
| 4 | Component Architecture | [docs/04-component-architecture.md](docs/04-component-architecture.md) |
| 5 | Repository Architecture | [docs/05-repository-architecture.md](docs/05-repository-architecture.md) |
| 6 | Plugin Architecture | [docs/06-plugin-architecture.md](docs/06-plugin-architecture.md) |
| 7 | Module Catalog & Contracts | [docs/07-module-catalog-contracts.md](docs/07-module-catalog-contracts.md) |
| 8 | ML Architecture | [docs/08-ml-architecture.md](docs/08-ml-architecture.md) |
| 9 | Data Architecture | [docs/09-data-architecture.md](docs/09-data-architecture.md) |
| 10 | Critical Data Flows | [docs/10-critical-data-flows.md](docs/10-critical-data-flows.md) |
| 11 | Versioning Architecture | [docs/11-versioning-architecture.md](docs/11-versioning-architecture.md) |
| 12 | Technology Decisions | [docs/12-technology-decisions.md](docs/12-technology-decisions.md) |
| 13 | ADRs | [docs/13-adrs.md](docs/13-adrs.md) |
| 14 | Open-Source & Licensing | [docs/14-licensing-strategy.md](docs/14-licensing-strategy.md) |
| 15 | Agent Development Architecture | [docs/15-agent-development-architecture.md](docs/15-agent-development-architecture.md) |
| 16 | Repository AGENTS.md files | [docs/16-repository-agents-md.md](docs/16-repository-agents-md.md) + [agents/](agents/) |
| 17 | Entire.com Architecture | [docs/17-entire-architecture.md](docs/17-entire-architecture.md) |
| 18 | Risks & Unknowns | [docs/18-risks-and-unknowns.md](docs/18-risks-and-unknowns.md) |
| 19 | Final Repository Blueprint | [docs/19-final-repository-blueprint.md](docs/19-final-repository-blueprint.md) |

Ready-to-copy agent instruction files live in [`agents/`](agents/).

## How to read this (by role)

- **Reviewer / stakeholder:** sections 1, 2, 3, 5, 18, 19.
- **App engineer / agent:** sections 4, 6, 7, 9, 10, 12 + `agents/unpolar.AGENTS.md`.
- **Plugin engineer / agent:** sections 6, 7 + `agents/unpolar-plugins.AGENTS.md`.
- **ML / training engineer / agent:** sections 8, 9, 11, 14 + `agents/unpolar-training.AGENTS.md`.
- **Maintainer / workflow:** sections 14, 15, 16, 17.

## Verification status

Technical claims about Apple platforms and Entire are marked **[verified]** (with
a source link), **[assumption]** (needs an experiment), or **[design choice]**.
Section 18 ranks the open unknowns. No benchmark numbers are invented; required
empirical validation is called out explicitly.
