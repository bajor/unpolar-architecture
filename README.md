# unpolar architecture

Verification-first architecture for an open-source, privacy-preserving application
that lets users reduce content they personally consider polarizing or unwanted.
Users choose their own filter and optional personalization. Minus/undo collect
examples; the system labels against confirmed criteria. The canonical
[product requirements](docs/02-product-business-architecture.md#20-product-intent-and-user-control)
remain authoritative.

**This is a documentation and infrastructure-design repository.** No product
features are implemented. Premium cloud training is excluded from V1. The comprehensive tree is a reference draft, not one merge-ready review.
The [first bounded architecture unit](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/2)
is separately published; detailed dependent units follow after its acceptance.
No PR has been merged. [Executed evidence and limits](docs/26-audit-and-evidence.md)
separate prepared code/specifications from operational safeguards.

The target has multiple repositories all under same project. Divided by functionalities or iOS/OSX apps so its easier for agents to work in isolated repo. Repositories should have complete feature
colocation and a pure immutable domain core. It's own skills or copies from generic repo of skills `github.com/bajor/skills`.
The user-selected `buildkite-pipelines` owns reusable modular CI/CD
(continuous integration and continuous delivery). Repositories reference pinned
shared implementations but can implement custom pipelines in repos; application-specific verification skills/scenarios stay
local. Existing architecture requirements remain here.

Start with the [executive summary](docs/01-executive-summary.md),
[repository map](docs/05-repository-architecture.md),
[33-rule enforcement matrix](docs/20-enforcement-matrix.md),
[Buildkite automations](docs/24-buildkite-automation.md), and
[infrastructure/bootstrap roadmap](docs/25-infrastructure-roadmap.md).
Functional-style, property and mutation gates are specified in
[section 27](docs/27-functional-core-verification.md).

## Document index

[The complete documentation index](docs/index.md) links all architecture views,
proposed ADRs, research, machine-readable design examples and verification terms.

| Reader/task | Reading order |
|---|---|
| Product/architecture review | 1, 2, 3, 4, 5, 7, 13, 18, 19 |
| Verification implementation | 20, 27, 28, 23, 24, 25 |
| Shared skills/Apple tooling | 21, 16, 22, 25, 26 |
| Model/privacy assurance | 8, 9, 10, 11, 14, 18 |
| Provenance/evidence | 17, 24, 26; research snapshot |

Ready policy templates are in [agents/](agents/). Contracts/plugins/training
filenames there are feature-scope references for the proposed monorepo, not
instructions to create separate repositories.

## Evidence conventions and maintenance

- **[verified]** identifies a linked source/help/source-inspection fact or a clearly
  bounded executed check. It never promotes documentation into runtime proof.
- **[design choice]** identifies proposed architecture, rules, schedules and commands.
- **[assumption]** identifies experiments/thresholds/compatibility still requiring proof.

Keep one authoritative home per fact, update indexes and diagrams with structural
changes, and supersede ADRs rather than erase history. New documents have type
metadata; the historical product clarification is preserved. Text diagrams are at
most 80 columns and have legends; Mermaid counterparts are for supporting viewers.
Every file stays below 1,000 lines. First-party product source must have no comments;
legal/tool necessities are narrowly recorded. No benchmark numbers are invented.

Generic skills and shared pipeline code are published in separate draft PRs,
not deployed integrations. Their URLs and exact heads are recorded in the
[publication manifest](docs/evidence/publications.json). Native Apple execution, protected CI admission and operational skill discovery remain prerequisites.
Independent source-review outcomes and current CI blockers are recorded with
the exact published heads; source review is not runtime proof.
