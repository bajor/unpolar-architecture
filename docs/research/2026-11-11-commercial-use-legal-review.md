---
type: Research
status: Applied to sections 14 and 18 on 2026-11-11
---
# Legal review: commercial use of models and training data (2026-11-11)

**Scope.** The open legal items in the
[commercial-use register](../14-licensing-strategy.md#commercial-use-register):
the pico training mix, the Gemma 4 prohibited-use page and the conditional
datasets, plus two items found on the way. Read at the source on 2026-11-11
UTC by an AI agent.

**Limits.** This is an engineering review of published terms and statutes.
It is not legal advice and it is not the "recorded legal approval" that
REQ-COMMERCIAL-USE requires for a conditional input; items marked
**counsel** still need a lawyer. Jurisdiction assumed: Poland and the EU,
where the developer is based **[assumption]**.

Tags: **[verified]** read at the linked source; **[verified, secondary]** from
law-firm or news commentary; **[assumption]** not checked.

## Summary

| Item | Finding | Status after review | Next action |
|---|---|---|---|
| Gemma 4 prohibited-use page | Does not apply to Gemma 4 | Approved, no condition | None |
| pico training mix | Apache-2.0 grant is clear; original text sources are undisclosed | Approved, with a release condition | Product owner asks the author for a provenance statement |
| Derived iOS weights | Permitted whether or not they are a derivative work of pico | Approved | Keep notices on the model card |
| FineWeb-2, Polish subset | A legal basis exists (Polish copyright act art. 26³) with conditions | Conditional | Counsel approves the conditions in section 3 |
| Measuring Hate Speech | The CC BY grant cannot cover the platform posts | Excluded | None |
| Social Bias Frames | Same as above | Excluded | None |
| Personal data in training text | GDPR applies to every web-text corpus | New counsel item | Legitimate-interest assessment before the first commercial training run |

## 1. Gemma 4 and Google's Prohibited Use Policy

- **[verified]** The [Gemma Terms of Use](https://ai.google.dev/gemma/terms)
  (last modified 2026-04-01) say: "The terms below apply to Gemma models
  listed in the Appendix at bottom of this page. For Gemma 4 terms, see the
  Gemma 4 license." The Appendix lists Gemma 1 to 3n and the specialist
  models, not Gemma 4.
- **[verified]** The Prohibited Use Policy is "incorporated by reference" into
  those Terms of Use. The [policy page](https://ai.google.dev/gemma/prohibited_use_policy)
  is dated 2024-02-21 and does not mention Gemma 4.
- **[verified]** The [Gemma 4 license](https://ai.google.dev/gemma/docs/gemma_4_license)
  page is the Apache License 2.0 text with no added use policy.

**Conclusion.** The policy binds Gemma 4 only through the Terms of Use, which
exclude Gemma 4. basal-omni-1.1-max (labeler) and basal-omni-1.0-ultra (pico's
teacher) are Apache-2.0 Gemma 4 derivatives with no extra use restriction.

## 2. pico training mix

- **[verified]** pico's [`MANIFEST.md`](https://huggingface.co/Remek/basal-omni-pico/blob/main/MANIFEST.md)
  lists 1,428,543 rows (`train.jsonl` sha256 `46edbd73…`): five rows of
  earlier basal mixes and 100,000 generated edge cases. It names no original
  text source and no license. The distillation targets come from
  basal-omni-1.0-ultra, a Gemma 4 31B model (section 1).
- By their names, 919,028 of the rows (the 1.8 / 2.0 mix, its max-tier
  variant and the 4.5B mix) are the training data of the basal-2.0 models,
  which were built on Bielik v3 **[assumption from the manifest labels]**.
  **[verified]** Bielik's
  [Terms of Use](https://bielik.ai/terms/) (version 1.1, 2025-07-31) cover
  "the base version of the Model and any fine-tuned versions thereof" and
  contain no clause on training data or on using outputs to train other
  models. They do not reach pico or its data.
- **Unknown.** Where the texts in the mixes came from. Polish rhetoric and
  hate-speech corpora are mostly research-only (BAN-PL, POLAR, MIPD), so
  their use cannot be ruled out from the card.

**Conclusion.** The Apache-2.0 grant on the weights is clear, and the
undisclosed training data puts pico in the same position as Qwen3.5 and
Gemma 4, which publish no data licenses either. The difference is a
single-author task mix in a field where research-only data is common.
pico stays approved, with a release condition: before the first commercial
release, record a written statement from the author (Remigiusz Kinas) that
lists the sources of the training mixes and their licenses, or confirms
that no non-commercial or research-only source was used. If a
research-only source was used, counsel decides. LIC-01 release mode fails
while the condition is open.

## 3. FineWeb-2, Polish subset

- **[verified]** The [dataset card](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2)
  releases the compilation under ODC-By 1.0 and adds: "The use of this dataset
  is also subject to CommonCrawl's Terms of Use." It notes that Common Crawl
  respects robots.txt at crawl time and offers an opt-out form.
- **[verified]** Common Crawl's [Terms of Use](https://commoncrawl.org/terms-of-use)
  (2024-03-07): "BY USING THE CRAWLED CONTENT, YOU AGREE TO RESPECT THE
  COPYRIGHTS AND OTHER APPLICABLE RIGHTS OF THIRD PARTIES"; the user bears
  all risk and indemnifies Common Crawl for claims from "use of Crawled
  Content for the purpose of developing, training, or deploying AI Systems".
  There is no ban on commercial use.
- **[verified, secondary]** Polish copyright act art. 26³ ust. 1, in force
  since 2024-09-20: "Wolno zwielokrotniać rozpowszechnione utwory w celu
  eksploracji tekstów i danych, chyba że uprawniony zastrzegł inaczej"
  (published works may be copied for text and data mining unless the
  rightholder reserved otherwise). For works available online, the
  reservation must be machine-readable. The February 2024 draft excluded
  generative AI models; that exclusion was dropped
  ([Wiliński](https://wilinski.legal/wiedza/prawo-autorskie-trening-ai-tdm-opt-out-ai-act),
  [Rzeczpospolita](https://www.rp.pl/internet-i-prawo-autorskie/art40003381-nowelizacja-prawa-autorskiego-sztuczna-inteligencja-wraca-do-lask),
  [Kluwer, draft](https://legalblogs.wolterskluwer.com/copyright-blog/tdm-poland-challenges-the-rule-of-eu-copyright-law/)).
  It implements EU directive 2019/790 article 4, which also limits retention
  of copies to what the mining needs.

**Conclusion.** Commercial training on the Polish subset has a legal basis
in Poland, provided these conditions hold. They are recommendations until
counsel approves them:

1. When the corpus is built, drop every domain that currently reserves text
   and data mining in machine-readable form: robots.txt disallowing CCBot or
   a listed AI-training crawler, or a TDMRep reservation. Record the check
   date and the number of dropped documents in the corpus manifest.
2. Keep raw texts only for the training or derivation run; keep IDs and
   hashes afterwards.
3. Never redistribute the texts, ship them in the app or put them in CI
   fixtures (already required by section 14).
4. Counsel confirms the conditions and the position outside the EU (the US
   fair-use position on training is unsettled).

## 4. Measuring Hate Speech and Social Bias Frames

- **[verified]** Both are CC BY 4.0
  ([MHS](https://huggingface.co/datasets/ucberkeley-dlab/measuring-hate-speech),
  [SBF](https://huggingface.co/datasets/allenai/social_bias_frames)). MHS
  texts are YouTube, Reddit and Twitter comments
  ([Sachdeva et al. 2022](https://aclanthology.org/2022.nlperspectives-1.11)).
  SBF texts come from Twitter, Reddit, Gab and Stormfront (card,
  `dataSource` field).
- The researchers can license their annotations, not posts written by other
  people on platforms whose terms restrict redistribution. This is the same
  reason the Polish Cyberbullying text is already excluded: its authors say
  Twitter's policies stop them from releasing it.

**Conclusion.** Excluded. English training does not need them: Civil Comments
is CC0, released by the platform's operator, and has 1,999,514 comments
(**[verified]** Hugging Face dataset viewer: train 1,804,874, validation
97,320, test 97,320).

## 5. Derived iOS weights

Section 14 asked whether distilled weights are a derivative work of pico.
**Conclusion:** the answer does not change what is allowed. Apache-2.0
section 4 permits distributing derivative works if the license, notices and
attribution travel with them and changes are stated. The derived model card
already carries the pico, Qwen and e5-small (MIT) notices, so both readings
are covered.

## 6. Personal data in training text

Web comments name and describe people, so building a training corpus from
FineWeb-2 or Civil Comments processes personal data under the GDPR. The
EDPB's [Opinion 28/2024](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf)
**[verified]** accepts legitimate interest as a possible legal basis for
developing AI models, subject to a three-step test (legitimate interest,
necessity, balancing), and says models trained on personal data are not
automatically anonymous. **Counsel item** before the first commercial
training run: a documented legitimate-interest assessment, a decision on
whether a DPIA (data protection impact assessment) is needed, and the
minimization steps (for example removing handles, e-mail addresses and URLs
before training). Bielik was excluded for a related reason: its terms ban
processing personal data at all.

## Request to send to the pico author

1. The original sources of each mix in `MANIFEST.md`, with their licenses
   or terms.
2. Whether any source is non-commercial or research-only (for example BAN-PL,
   POLAR, MIPD or PolEval data).
3. How the 100,000 generated edge cases and the gold labels were produced
   (which models).
4. Consent to quote the answer in unpolar's license register.
