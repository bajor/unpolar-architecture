---
type: ADR
status: Proposed
amends: "0070 (the protected-environment approval of POL-01 also holds every decision PR in this repository, every engine PR in the inference repository, and every job that publishes a version)"
---
# ADR-0074: The owner approves every decision, every engine change and every published version

## Context

**[user requirement, 2026-12-16 UTC, iPad review of PR #31]** PR #31
(ADR-0073) was merged before the owner had reviewed it, and was reverted
(PR #32). The owner asked that every decision PR wait for a manual
approval, that every PR of the portable engine wait for one, and that the
CI/CD deployment of every version be approved manually.

Facts:

1. The `main` ruleset of this repository requires a pull request and the
   `ci-gate` check, with 0 approving reviews **[verified 2026-12-16,
   `gh api repos/bajor/unpolar-architecture/rules/branches/main`]**.
2. The agent opens pull requests with the owner's GitHub account
   (`bajor`) **[verified 2026-12-16, PR #33]**. GitHub does not let an
   author approve their own pull request, so a ruleset that requires one
   approving review would block every merge.
3. The product repository already holds a human approval that works for
   one maintainer: POL-01 runs `policy-approval` on the protected GitHub
   Environment `protected-paths` (required reviewer: the owner), and
   `ci-gate` waits for it ([ADR-0070](0070-github-hosting-and-github-actions-cicd.md),
   [section 20.4](../20-enforcement.md#204-protected-paths)).
   [Section 20.1](../20-enforcement.md#201-threat-model) assumes agent
   tokens cannot approve protected environments.
5. Today that assumption does not hold structurally. The agent works as
   the owner's account, with a fine-grained token in `GH_TOKEN` and an
   OAuth token with the `repo` and `workflow` scopes in the keyring
   **[verified 2026-12-16, `gh auth status`]**. GitHub cannot tell the
   owner's approval from an API call made with those tokens. What stops an
   agent today is the harness permission gate, which denied the agent's
   `gh pr merge` twice on 2026-12-16, and decision 5 below.
4. Only the external TestFlight beta (card 065) publishes through the
   protected Environment `release-approval` today. A DecisionKit release
   (REL-02, card 078b) and an `@unpolar/sites` release (card 036g) are
   tagged automatically after a green `main`.

## Decision

1. **Decision PRs wait for the owner [user requirement; mechanism: design
   choice].** In `github.com/bajor/unpolar-architecture`, every pull
   request is a decision PR unless it changes only bookkeeping: a card's
   `status` field and the R1 handoff file
   `docs/r1-delivery/HANDOFF.md`. A decision PR runs a `decision-approval`
   job on the protected Environment `decision-approval` (required
   reviewer: the owner), and `ci-gate` waits for it (gate POL-02).
2. **Engine PRs wait for the owner [user requirement].** From R2, in
   `github.com/bajor/unpolar-inference`, `engine/**` and `contract/**` are
   protected paths. Every PR that touches them waits on
   `protected-paths`, as POL-01 does (gate POL-02; card PEG-01).
3. **Every published version waits for the owner [user requirement].**
   A job that publishes a version runs on the protected Environment
   `release-approval` and waits until the owner approves that run (gate
   REL-03). A version is anything a consumer pins or a user installs: a
   DecisionKit release tag and its assets, an `@unpolar/sites` release,
   a TestFlight or App Store build. The performance site and other reports
   are not versions and publish without an approval **[design choice]**.
4. **Approval binds to one commit [design choice].** An environment
   approval approves one workflow run. A new push starts a new run, which
   waits again. So an approval never carries over to code the owner has
   not seen.
5. **The owner approves after reading [user requirement].** The agent
   opens the PR, reports its checks and says it is ready for review; it
   never asks for, performs or simulates the approval or the merge. A
   design PR is read first, often as a review PDF on the iPad.

Rejected:

- **One required approving review in the ruleset.** It blocks every merge,
  because the agent's PRs are authored by the owner's account (fact 2).
- **A separate bot account for agents now, whose PRs the owner reviews.**
  It is the only structural boundary (fact 5), but it needs a new account,
  its tokens, a change to every repository's access and to every
  harness's login. It is the recommended next step (Q-C) and changes
  nothing that POL-02 and REL-03 require.
- **A label the owner adds.** The agent acts with the owner's account and
  could add the same label; an environment approval cannot be made by an
  agent token (fact 3).

## Consequences

- Every decision costs the owner one deliberate click per pushed commit.
  Bookkeeping PRs of the R1 delivery loop keep flowing without one.
- REL-02's automatic release from a green `main` becomes "prepared
  automatically, published after approval": the release job waits in
  `release-approval`, then tags and uploads as REL-02 states.
- When each part starts is open:
  **Q-A** for decision PRs here, now (a workflow job and an environment)
  or with R2; **Q-B** for DecisionKit and `@unpolar/sites` releases, now
  (an added deliverable on the planned cards 078b and 036g) or with R2.
  The proposed default for both is now **[design choice]**. Until the
  owner answers, POL-02 and REL-03 are recorded and required from R2.
  **Q-C**: do agents move to a separate GitHub account (or a GitHub App)
  that cannot approve environments or merge? Proposed: yes, before R2
  engine work starts, so the boundary no longer rests on the harness
  permission gate alone.
- The owner configures each environment once; agent tokens cannot.

## Verification

Gates POL-02 and REL-03 in
[section 20.3](../20-enforcement.md#203-gate-catalog), with fixtures in
[section 20.3](../20-enforcement.md#pol-02-and-rel-03-owner-approval).
In the inference repository, card
[PEG-01](../r2-delivery/tasks/PEG-01-owner-approval-of-engine-prs-and-releases.md)
implements them. This repository runs none of these checks yet.
