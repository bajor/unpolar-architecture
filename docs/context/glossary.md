---
type: Reference
---
# Vocabulary

| Term | Meaning and authoritative section |
|---|---|
| CI/CD | Continuous integration and continuous delivery: automated checks and authorized release workflows; Buildkite. Section 24. |
| Request budget | Per Mac model: post token limit, wrapper tokens, request token limit and parallel sequences, bound to its tokenizer and wrapper; shipped with the model. Section 30.10. |
| WASM backend | A candidate runtime for the iOS encoder in the extension's JavaScript (ONNX Runtime Web, CPU `wasm` provider). Not adopted in R1; the spike decides it. Section 30.11, ADR-0032, WASM-01. |
| Preparation stamp | A small record the app writes next to each prepared model: artifact digest, app build, validation version, OS build, runtime and tokenizer versions. The extension maps the model only when it matches its own build; otherwise the request is unavailable until the app prepares again. Section 30.2. |
| Post token limit | The most tokens of an item's text a model reads; longer text is cut to its first tokens. Section 30.10.2. |
| Request token limit | The most tokens a complete request (wrapper and post; no prompt) may have. Section 30.10.2. |
| Category head | A matrix of one row per category, applied by the app to the Mac model's last-token hidden state; gives one probability per category. Section 30.10.4, ADR-0031. |
| Module | A directory listed in `modules.yaml` with one owner, languages and declared dependencies. Section 5.4. |
| Feature | A module of kind `feature`: one user capability with all its code, tests and fixtures under `features/<id>/`. Section 4. |
| Site plugin | The bundled TypeScript and fixtures for one website (X, YouTube and later others) under `features/content-filtering/sites/<site>`, listed in the registry's `sites` field; it acts only while the user has its site on. Section 6. |
| Site catalog | `shared/contracts/sites/catalog.json`, generated from the `sites` field: each plugin's `SiteId`, name, match patterns and what it reads. Section 6. |
| Site status | What the popup and the app show for each site: `Paused`, `Off`, `NeedsSafariAccess`, `Degraded` or `On`, computed by a pure function in `filter-settings`. Section 6. |
| Module registry | `modules.yaml`, the single source for ownership, dependencies and requirement IDs. Section 5.4. |
| Affected closure | Changed modules plus every module that depends on them, transitively. Section 5.5. |
| Root set | Repository-wide files (Makefile, locks, CI and hook configuration) whose change selects every module. Section 5.4. |
| Gate | A required check with a stable ID, a command and a failure rule. Section 20.3. |
| Protected path | A file whose change makes Buildkite wait for a maintainer to unblock the build. Section 20.4. |
| Block step | A Buildkite step that pauses a build until a permitted person unblocks it. Section 24.4. |
| `if_changed` | Buildkite step attribute that skips a step when none of its globs match the changed files. Section 24.2. |
| Contract | Validated messages, invariants, errors and compatibility rules at a boundary, with golden fixtures. Section 7. |
| Pure function | Same immutable inputs give the same result, with no side effects. Section 27. |
| Effect shell | Adapters that own resources and execute declared effects. Section 27. |
| IPC | Interprocess communication on the device, such as Safari JavaScript to the native extension; not an upload. |
| MCP | Model Context Protocol; Apple's official Xcode access is `xcrun mcpbridge`. Section 22. |
| Property test | Generated inputs or command sequences checking an invariant, with shrinking and replay. Section 27. |
| Mutant | A deliberate small code change; a good test suite fails on it. A compile error is not a kill. Section 27. |
| TLA+ | Specification language with a model checker, used for two state machines. Section 23. |
| Profile | A platform's model, runtime and caps behind the shared `InferencePort`: `ios-encoder` or `macos-decision`. Section 30. |
| Model cap | Maximum model artifact bytes and peak handler footprint per profile. Section 29.3. |
| Memory ledger | `perf/memory-ledger.yaml`: every allocation charged to the handler, steady or transient, with its maximum bytes; mapped weight files are recorded but not summed. Section 29.4. |
| RedactedText | The only form in which captured text can be stored, synced or exported: built by the redactor after Apple's `NSDataDetector` replaced links, e-mail addresses, phone numbers and postal addresses with placeholders. Section 31.2. |
| Runtime envelope | The measured runtime settings per profile in `perf/budgets.yaml` (compute units, shapes, llama.cpp options); PERF-08 rejects anything outside it. Section 30.2. |
| Floor devices | iPhone Air, iPad Air M3 and MacBook Air M4: the tested reference, the required performance devices and the source of every measured number. The App Store also admits weaker Apple silicon devices, which are untested. Section 29.5. |
| Work-count test | Deterministic test of messages, items, tokens and re-classifications per fixture (PERF-06). Section 29.6. |
| Primary model | The Mac profile model (`macos-decision`): the only model trained or fine-tuned for a starting model or personal adaptation. Section 8.10. |
| Derived model | The optimized iPhone and iPad decision model derived from the primary; the reference recipe uses an encoder student, pruning and quantization. Not necessarily the same architecture or question interface; never trained on labels. Section 8.10. |
| Distillation | Training a small student model to reproduce a larger model's output scores on unlabeled text. Section 8.10. |
| Teacher and student | Distillation terms for the primary model (teacher, Mac) and the derived model distilled from it (student, iPhone and iPad). Section 8.10 rule 5. |
| Collected data screen | The screen in the containing app that lists every collected row, removes rows, previews exports and shows collection statistics. Section 31.7. |
| Performance record | A model's device cost against the budgets (artifact bytes, load increment, peak footprint, latency), kept with every model and shown in the model history; no quality numbers. Section 8.7. |
| OK sample | One random item the user scrolled past without marking it, collected and redacted with each minus mark; the no example paired with that mark in training. Sections 2.0 and 6. |
| Text hash | SHA-256 over a row's site ID and stored text, computed only during an export; the export removes OK samples whose hash matches a marked row. Section 10. |
| Storage window | The most text a stored row holds: the stock Mac model's post token limit, counted with the pico tokenizer, the same on every device. Section 30.10.3. |
| Category | What a model detects, answered yes or no per item: six built-in categories for stock pico, LLM-named clusters for a personal model. Section 8.3. |
| Derivation record | Written by each derivation: teacher tuple hash, recipe and corpus digests and the Mac screen level. Section 8.10. |
| Model release | The unit users import: a signed `release.json` listing every file by SHA-256, shipped as one tar file, holding a Mac model, an iPhone and iPad model, or both. Each platform's model is chosen and rolled back separately. Section 8.10 rules 5 and 6. |
| Head-only derivation | Distilling only new output heads onto the frozen released student backbone, one head per personal category. Premium runs a full derivation instead. Section 8.10. |
| Jev-type model | A typed-decision model: a state and typed questions (`noul`, `choice`, `score`, `multi`) in, one probability per answer out, nothing generated. basal-omni-pico is one. unpolar uses this format only as the stock bake's teacher; the app's Mac models are prompt-free (ADR-0031). Section 30.4. |
| License register | The commercial-use list of approved and excluded models, tools, datasets and corpora (no conditional status: only inputs legal without anybody's approval); LIC-01 checks every run against it. Section 14. |
| Naming LLM | basal-omni-1.1-max, run locally on user-controlled or Premium hardware; names each cluster of collected rows as a category for personal training. Never shipped. Section 8.8. |
| Extension handler | The Safari native app extension process that receives `sendNativeMessage` calls and runs inference. Section 30.3. |
| App Group container | Storage shared by the containing app and its extensions. Section 30.3. |
| Device coverage | Every device the deployment target supports; none excluded. Section 29.5. |
| Device lab | A Buildkite agent Mac with tethered physical devices for benchmarks. Section 29.6. |
| Budget | A per-device maximum for latency, memory, energy or responsiveness in `perf/budgets.yaml`. Section 29.4. |
| Trail and change | Entire project work item and one repository branch in it; provenance, not proof. Section 17. |
| Generic skill | Reusable agent workflow whose source is `github.com/bajor/skills`, copied with a lock. Section 21. |
| Local skill | Application-specific workflow that exists only in the product repository. Section 21.5. |
