---
type: Architecture View
status: Proposed
---
# 14. Licensing and supply-chain provenance

**[design choice]** First-party project code/docs use Apache-2.0. Upstream code,
skills, datasets, weights and user content retain their own terms. This does not
claim that every dependency, dataset or generated adapter can be redistributed.
[Apache's license text](https://www.apache.org/licenses/LICENSE-2.0) is the governing
source for that license, not an agent's summary.

## Adoption records

| Material | Required record and treatment |
|---|---|
| First-party implementation | Project LICENSE/NOTICE and contributor/release provenance; no source comments except exact unavoidable legal/tool metadata |
| Vendored generic skills | Provenance from `bajor/skills/catalog.json` (upstream repository, path, full SHA, hashes); upstream license files copied unchanged. pstack material: SHA 4161d4ef5051574e825ffe70e2f43a2e49e4b3db, MIT. Dimillian material, if adopted: SHA 05ba982bfeb0d77d3c97d4542b0ee15034d05f84, MIT |
| Base model/runtime | Exact artifact/source revision, complete upstream license/NOTICE, transitive base lineage, tokenizer/runtime and distribution constraints |
| Dataset | Immutable source/content revision, actual applicable terms, collection/annotation provenance, permitted uses, attribution and restrictions |
| Personal capture/export | User-controlled private material, destination consent and retention/deletion contract; not project-owned public training data |
| Produced model/adaptation | Dataset/base lineage, applicable inherited obligations, evaluation and explicit redistribution approval; no automatic Apache relicensing |
| Distillation corpus and derived model | Corpus terms must permit training use. The derived model card lists the student initialization license (e5-small MIT), the primary it learned from (pico, Apache-2.0, with Qwen attribution) and the corpus terms; whether distilled weights are a derivative work of the primary needs legal review |

**[verified, upstream licenses]** Copied skill notices are MIT:
[pstack](https://github.com/backnotprop/pstack/blob/4161d4ef5051574e825ffe70e2f43a2e49e4b3db/LICENSE)
and [Dimillian](https://github.com/Dimillian/Skills/blob/05ba982bfeb0d77d3c97d4542b0ee15034d05f84/LICENSE).
The skills catalog and the vendored copies preserve them. Zero-comment enforcement cannot remove
upstream legal protections. [Basal's reviewed NOTICE](https://github.com/rkinas/basal/blob/38b7a954bbc46750e76df0546b2aa056fa48086a/NOTICE)
must be evaluated per selected model family and actual artifact, not generalized
from the Python repository to every weight file.

## Dataset candidates are not approved inputs

The old draft named Measuring Hate Speech, Social Bias Frames, GoEmotions,
Hyperpartisan News, Propaganda_Eval, clickbait/spam sets, ToxiGen, SemEval PTC and
Czech propaganda corpora. Those are research leads, not a licensed seed blend.
This refactor does not retain an unlinked dataset-card field as verified legal
approval or infer that emotion/clickbait labels are manipulation labels.

Before an input is admitted, the trainer's manifest must identify its exact
revision/terms, jurisdictional/content constraints, redistribution status,
training purpose, label mapping, languages, bias and privacy conditions. Ambiguous,
restricted or missing terms block redistribution and may also block private use;
"only a local experiment" does not waive upstream restrictions. Do not publish
raw private user text or licensed corpora in CI fixtures/model cards.

Dependency and artifact checks verify immutable pins, checksums, approved formats,
license records and known vulnerability policy. A signature proves identity only
when the signer is trusted. Unknown dependencies/weights/generators are not
approved merely because an agent can download them. App Store distribution needs
its own current policy/signing/entitlement validation; permissive source licensing
alone does not guarantee approval.

**Acceptance:** every distributed payload has complete provenance and preserved
notices; no unapproved dataset/model enters a public artifact; tampered digest,
missing attribution, restricted material or unknown signer causes a nonpassing
supply-chain gate. No blanket compatibility or legal-rights assurance is claimed.
