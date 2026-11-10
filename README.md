# unpolar architecture

Architecture and engineering governance for an open-source application that lets
users reduce content they personally consider polarizing or unwanted, through
privacy-preserving local inference on Safari for iPhone, iPad and Mac.

The verification-first foundation defines
product invariants, repository/module ownership and the enforcement contract.
It contains documentation only; no product feature or operational gate is claimed.

Read [the foundation](docs/architecture-foundation.md), then
[ADR-0013](docs/adr/0013-repository-boundaries.md). The
[full reference draft](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/1)
contains the larger target specification and planned follow-up units; it is not a
single bounded review unit. Further specifications cover detailed typed contracts/state/privacy
and then protected CI, Apple tooling, skills and automatic bootstrap.

Generic skills live in [tools-configs](https://github.com/bajor/tools-configs).
Reusable CI pipelines/checks live in
[buildkite-pipelines](https://github.com/bajor/buildkite-pipelines).
Application-specific verification skills, feature descriptors and scenarios stay
inside the future product repository. Consumers pin shared implementations rather
than independently maintain copies.

[Document index](docs/index.md). Project license: Apache-2.0; third-party materials
retain their upstream terms.
