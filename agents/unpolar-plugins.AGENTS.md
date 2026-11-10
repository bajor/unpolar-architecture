# Site adapter scope policy for unpolar

Retained template filename; do not create a separate plugins repository.
Work under features/content-filtering/adapters/sites/<site>, with feature-owned
fixtures/tests and the product root policy.

- Keep site extraction, lifecycle and presentation adapters private to the feature.
  No model loading, preference persistence, training or external upload in site code.
- Use bounded source/text snapshots and explicit identity, page/content revision,
  request/policy/model/reveal generations. Reject stale replies and recycled nodes.
- Minus/undo capture is inference-independent; no plus/manual annotation UI.
- Dim/reveal never removes content or breaks keyboard/accessibility access. Reveal
  and disable override older work. Unsupported extraction dims nothing explicitly.
- Safari content script relays through background code to the native app extension.
  Do not assume the containing iOS app is always running or can push to JavaScript.
- Keep pure transformations immutable; DOM and browser APIs are scoped effects.
  Add no comments/suppressions or independently copied global helper logic.
- Update the local feature descriptor/tests, run fixtures plus native observable
  journeys, property/mutation guards and required evidence. Use approved Apple
  skills/official tools for native verification; no silent alternative MCP.

Acceptance: generation, retry, permission, worker-unload/app-stopped and extraction-
failure scenarios pass current trusted checks; other site adapters remain isolated.
