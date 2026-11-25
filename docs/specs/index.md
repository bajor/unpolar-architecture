# Machine-readable design examples

These files show the shape of product-repository configuration. They are not
deployed. `null` values are filled by the bootstrap PRs in
[section 25](../25-roadmap.md).
The registry and pipeline examples show the full R3 target. Bootstrap starts with
R1 scope; REL-01 requires generated steps and imports to match `target_release`,
and rejects copying these full-target examples unchanged into R1.

- [Module registry](modules.example.yaml): section 5.4.
- [Generated Buildkite steps](steps.example.yml): section 24; passes the
  Buildkite pipeline schema validator.
- [Nightly pipeline](nightly.example.yml), [release pipeline](release.example.yml)
  and [model-artifact pipeline](model-artifact.example.yml): section 24.1;
  each passes the Buildkite pipeline schema validator.
- [Site document](site-document.example.json): the shape a user pastes to
  import a site, [section 6](../06-plugin-architecture.md#the-site-document).
  The app decodes it strictly, so a real document carries no other key.
- [Skills lock](skills.lock.example.json): section 21.
- [Performance budgets and caps](budgets.example.yaml): section 29.3.
- [Memory ledger](memory-ledger.example.yaml): section 29.4; the entries sum to at most each profile's cap.
- [License register entries](licenses.example.yaml): section 14; read by LIC-01.
- [Batch, snapshot index and signed release JSON Schema](secure-delivery.schema.json):
  normative version 1 wire shapes; protocol and semantic checks in [section 32](../32-secure-training-model-delivery.md).
  `model-artifact.example.yml` above is a pipeline, not an artifact manifest.
