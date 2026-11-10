# AGENTS.md: unpolar-architecture

Documentation-only architecture and verification specification. The current user
explicitly authorizes an infrastructure roadmap and shared-infrastructure drafts;
this does not authorize product features, premium services or merges.

1. Preserve docs/02 product requirements and ADR-0012: user-defined filtering,
   independent model/personalization choices, minus/undo, system labeling without
   mandatory user annotation, consent and local inference.
2. Keep feature ownership/contracts, proposed ADRs, indexes and diagrams consistent.
   Supersede accepted history with explicit records; do not silently rewrite it.
3. Use pure immutable domain/effect-boundary rules, property/mutation assurance and
   deterministic zero-comment policy. Detailed specifications live in docs/20-28.
4. Label linked source facts, executed evidence, design and assumptions. A source
   inspection, dispatcher test or transcript cannot establish native/app/CI proof.
5. Keep ASCII diagrams <=80 columns with legends and Mermaid counterparts for
   supporting viewers. No em dashes or invented benchmark numbers; <1,000 lines/file.
6. Validate Markdown links/frontmatter/indexes, JSON examples, shell recipes and
   diagram structure/rendering where available. Report unavailable rendering/tooling.
   Do not invent application tests for this documentation checkout.
7. Generic skills belong in the selected common repository, app-specific workflows
   stay local; shared pipelines/checks belong in bajor/buildkite-pipelines. Preserve
   unrelated configuration/worktrees and remote URLs.
8. Inspect Entire status/help and current Trail. Capture is enabled/manual push;
   a private checkpoint destination is not verified. No setup/auth changes or
   automatic transcript publication. Machine feedback uses findings.
9. Explain the actual diff and checks, obtain commit confirmation, then use the
   host's publication workflow. No PR merge. Keep every publication reviewable
   within the project's 15-minute rule; oversized dependent drafts remain planned.

Acceptance: internally consistent indexed specifications, complete rule-to-evidence
mapping, reproduced checks with explicit limits, preserved user intent and privacy,
and honest publication/review status. No runtime capability is claimed unexecuted.
