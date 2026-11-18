---
id: "P03a"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03"]
status: Planned
---
# P03a. Allow verification-skill edits only as approved skill-only changes

**[user requirement, 2026-11-18]** Add a CI check and a pre-commit check that
fail when a change modifies a verification skill. A change must not alter the
skill that verifies it.

**[user decision, 2026-11-18]** A change that modifies only skill files can pass
validation if a maintainer approves it. Any other change that modifies, deletes
or renames an existing verification skill fails.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Skill rules](../../21-skills.md#211-rules)
- [Protected paths](../../20-enforcement.md#204-protected-paths)
- [SKL-02 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [Task P03](P03-skill-lock-and-discovery.md)

## Dependencies

- P03: `skills.lock.json`, `tools/repo check-skills` (SKL-01) and the
  `.agents/skills/` folders. SKL-01 only compares vendored copies with the lock,
  so a change that edits a skill and its lock entry together passes it.
- P01: `.githooks`, installed by `make bootstrap`, and `make check-fast`.

## Deliver

1. Add `verification_skills` to `tools/repo/protected-paths.yaml`: the path
   patterns of every verification skill, root and component folders. It is the
   only list. Tasks P04 to P12 each add their skill's path in the task that
   creates it. A skill vendored from `bajor/skills` that
   `create-verification-skill` or `maintain-verification-skill` produced is
   listed when it is vendored.
2. Add `tools/repo check-verification-skills` (SKL-02) to `make check-fast`.
   It compares the change with its base and fails when a listed path that
   exists in the base is modified, deleted or renamed and the change also
   touches a path other than verification-skill paths and `skills.lock.json`.
   Adding a new skill is not a failure. The failure names the skill, the file
   and the base.
3. Base for each stage: the staged diff against `HEAD` in the pre-commit hook;
   the merge base with `origin/main` in `make check`, the pre-push hook and
   Buildkite. A rebase that leaves the skill unchanged passes.
4. A change that modifies, deletes or renames a verification skill and touches
   only skill paths and the lock passes SKL-02. The protected-path block step
   (section 20.4) keeps its build blocked until a maintainer approves it, so it
   passes validation only with that approval. Add `verification_skills` to the
   block step's protected patterns.
5. Keep the SKL-02 row of the gate catalog and the section 20.4 bullet true to
   what the tool does; change them in the same change if they differ.

## Verification and evidence

On disposable branches, run each and record the result locally and in
Buildkite:

- edit one line of an existing verification skill together with a product file;
- edit it together with its `skills.lock.json` entry only;
- delete a skill and rename a skill, each alone and each with a product file;
- add a new skill with its pattern;
- rebase a branch that does not touch a skill.

Without `--no-verify`, run the pre-commit hook on a staged skill edit mixed with
a product file and confirm the commit is refused; then stage a skill-only edit
and confirm the commit is accepted.

## Stop conditions

Do not exempt a skill, a path or an author by an environment variable or a
flag. Do not edit a verification skill to make this check pass. If a skill that
verifies the check's own source is needed, create it in a skill-only change.

## Acceptance

- A skill edit, delete or rename mixed with a product file: SKL-02 fails with
  the skill and file name, locally and in Buildkite, and the pre-commit hook
  refuses the commit.
- The same edit, delete or rename alone: SKL-02 passes, and the build stays
  blocked until a maintainer approves it, so it passes only after approval.
- A new skill and an unrelated rebase pass SKL-02.
- The skill list lives only in `tools/repo/protected-paths.yaml`; GEN-01 and
  the gate catalog report no second copy.
