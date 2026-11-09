# 14. Open-Source and Licensing Strategy

## 14.1 Recommendation: Apache-2.0 across the project

**Code, model adapters, and taxonomy prompts: Apache-2.0** in every repo.

Why Apache-2.0 over the alternatives:

| Option | Verdict | Reason |
|---|---|---|
| **Apache-2.0** | **chosen** | permissive (allows self-host, contributions, and a commercial managed service), has an explicit **patent grant**, App-Store-compatible, and **matches basal** (also Apache-2.0) so there is no base-model friction |
| MIT | viable | simpler but **no patent grant**; Apache-2.0's patent clause is worth having for an ML project |
| MPL-2.0 / LGPL (weak copyleft) | not chosen | file/library-level copyleft deters some permissive contributors; marginal benefit here |
| GPL/AGPL (strong copyleft) | **rejected** | App Store distribution friction (GPLv3 anti-tivoization vs. Apple signing/DRM has well-known conflicts) and it would hinder the permissive community the project wants |

App Store compatibility note: permissive licenses (Apache-2.0/MIT/BSD) are the safe
choice for App Store binaries; **GPL-family licenses are the known problem** because
of their anti-DRM/relicensing terms vs. Apple's signed distribution. Using
Apache-2.0 for our code avoids this entirely. [design choice grounded in the
well-documented GPL-vs-App-Store conflict]

## 14.2 Three different things get three different treatments

The brief is explicit: do **not** assume publishing training code grants
redistribution rights to third-party model weights, user content, or datasets.

| Asset | License | Who owns it |
|---|---|---|
| **Source code** (app, plugins, contracts, training, docs) | Apache-2.0 | the project |
| **Model weights we produce** (LoRA adapters) | Apache-2.0 **+ NOTICE** crediting CC-BY data sources; base model is basal-2.0 (Apache, Bielik v3) | the project / the user who trained their own |
| **Base model** (`basal-2.0-mini`/`-max`) | Apache-2.0 (Remigiusz Kinas; Bielik v3 base) | upstream; we depend, we do not relicense [verified: basal NOTICE] |
| **Third-party datasets** | **their own upstream licenses, never relicensed** | upstream; we publish a **manifest**, not the data |
| **User content / feedback** | the **user's**; stays local/iCloud; only exported by explicit action | the user |

### Clean-licensing rule for the shipped model

The **publicly shipped** initial model is fine-tuned **only** on data whose license
permits redistribution and derived models (CC-BY, Apache-2.0, MIT), with attribution
in a NOTICE file. Datasets with research-only or unclear terms (ToxiGen, SemEval
PTC, Czech CZLC) are **documented and mapped** in the datasheet but used only in a
user's **own local** experiments, never baked into a redistributed artifact.

## 14.3 Dataset manifest / datasheet (transparency requirement)

Because the user wants people to know exactly what the model was fine-tuned on,
`unpolar-training` ships a **public dataset manifest** and a datasheet. Per
dataset it records: source URL, revision, license (verified), redistribution status,
which categories it supervises, language, and known biases. Each released **model
card** pins the exact dataset revisions + taxonomy version (dataset→model
traceability, docs/09, docs/11).

Verified seed-blend licenses (via the Hugging Face API):

| Dataset | License | Supervises |
|---|---|---|
| `ucberkeley-dlab/measuring-hate-speech` | CC-BY-4.0 | dehumanization, us-vs-them (continuous score) |
| `allenai/social_bias_frames` | CC-BY-4.0 | dehumanization, polarizing framing |
| `google-research-datasets/go_emotions` | Apache-2.0 | rage bait, fearmongering (emotion) |
| `SemEvalWorkshop/hyperpartisan_news_detection` | CC-BY-4.0 | us-vs-them / polarization |
| `NousResearch/Propaganda_Eval` | MIT | fearmongering / propaganda rhetoric |
| clickbait set (`christinacdl/...` Apache-2.0 or `marksverdhei/...` MIT) | permissive | rage/engagement bait |
| `Deysi/spam-detection-dataset` | Apache-2.0 | spam |

Documented-but-restricted (not in the shipped model): ToxiGen (usage agreement;
valuable for lowering false positives via benign group mentions), SemEval-2020
Task 11 PTC (research-only; best technique taxonomy fit), CZLC Czech propaganda
sets (license unverified; useful for Slavic/Polish coverage).

Known gaps recorded as risks (docs/18): no clean open **ads** dataset (bootstrap
with the teacher + a small seed); English-heavy (thin Polish coverage); several
sets are news not comments (closed over time by the teacher-labeling loop).

## 14.4 Minimal governance model

Deliberately small (no enterprise governance):

- **Maintainer responsibilities:** own the contracts repo and the taxonomy; triage
  issues; cut releases; run the security process.
- **Contributions:** PR/Trail-based; a CLA is **not** required for Apache-2.0 (the
  inbound license is Apache-2.0 by the DCO/"inbound=outbound" convention);
  contributors sign off commits (DCO).
- **Compatibility policy:** `unpolar-contracts` is SemVer; breaking changes
  need a major bump + the cross-repo change protocol (docs/15).
- **Release versioning:** SemVer per repo; the app pins contract + plugins +
  taxonomy versions; model cards pin dataset + taxonomy versions.
- **Security reporting:** a `SECURITY.md` with a private disclosure contact and a
  stated response window; model-supply-chain issues (malicious artifacts) are
  in-scope.
- **Public documentation:** this architecture repo + per-repo READMEs + the
  datasheet.
- **Ownership of shared contracts:** the maintainer; no repo may silently change a
  shared contract (docs/15, docs/16).
