---
id: "P11"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P10-bdd"]
status: Planned
---
# P11. Add shared typography tokens and the visual-check gate

**[user requirement, 2026-11-18]** A mandatory `visual-check` caps each app,
including its extension UI, at three base font sizes, enforces shared
typography tokens and preserves accessibility text scaling.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Layout](../../05-monorepo.md#53-layout)
- [GEN-01 and failure behavior](../../20-enforcement.md#203-gate-catalog)

## Dependencies

- 018: app and extension targets to check.
- P04 and P07: the root `AGENTS.md` rules that a new component lands with its
  drift skill and changelog.

## Deliver

1. Add one typography token source in a new shared component, registered in
   `modules.yaml` with its changelog and drift skill, whose path goes into
   `verification_skills` (SKL-02, task P03a). It defines at most three
   base sizes, each bound to a platform text style so it follows the user's
   text size: Dynamic Type on iPhone and iPad, the system text size on Mac,
   and relative CSS units in extension pages. Generate the Swift and CSS forms
   from it; GEN-01 checks them.
2. Add `make visual-check`, run per app over the app's Swift UI code and its
   extension styles. It fails when an app uses more than three base sizes, a
   font or size not from the tokens, or a fixed size that ignores the user's
   text size. Parse Swift and CSS with qualified, approved maintained parsers;
   an unparseable file fails.
3. Run it in `make check-fast`, so hooks (task P14) and Buildkite (task P15)
   use the same script. Its gate is STYLE-01, which task 061b extends to the
   website; record the token component in section 5.3.

## Verification and evidence

Use fixtures per app: a fourth size, `.font(.system(size: 15))`, a pixel
`font-size` in the popup, token-only code, and the same token used in the app
and its extension (counted once).

## Stop conditions

Do not count sizes with text search; a missed size is a false pass. Do not
lower accessibility scaling to fit a layout.

## Acceptance

- Each failing fixture fails `make visual-check` with app, file, line and the
  sizes found; token-only code passes.
- The check runs in `make check-fast` and in the Buildkite check.
- On the largest accessibility text size, the shells' text scales, shown by a
  screenshot pair per app.
