---
type: Issue
id: "BMB-R4-01"
trail: J
release: R4
repository: github.com/bajor/unpolar-architecture
depends_on: ["BMB-R2-01", "R3-06"]
owner_gate: false
status: Deferred
---
# BMB-R4-01. Check Bombadil's Safari support again and plan its R4 tests (R4)

**[user requirement, 2026-12-22 UTC; moved to R4 2026-12-24 UTC; Deferred to start of R4]**
At the beginning of R4, when R2 has shipped and as imported site documents
(`080`–`082a`) begin, repeat the check of
[BMB-R2-01](BMB-R2-01-bombadil-safari-check-and-test-plan.md):
can [Bombadil](https://github.com/antithesishq/bombadil) drive Safari, and
where in this project do its tests fit? No other card waits for this one.
The card carries trail `J` because it rechecks Safari support ahead of R4's
imported site documents (`080`–`082a`).

## Read first

- [BMB-R2-01](BMB-R2-01-bombadil-safari-check-and-test-plan.md) and its
  recorded result
- [R3-06](R3-06-r3-release-signoff-and-multi-platform-closure.md) (R3 release
  closure unlocking R4)
- [R2 delivery README](../README.md) (R4 section and track J)
- [080](../../r1-delivery/tasks/080-site-document-contract.md) and
  [082a](../../r1-delivery/tasks/082a-run-imported-sites.md) (imported site
  documents)

## Deliver

1. **Check support** with step 1 of `BMB-R2-01` on the current Bombadil and
   Safari releases, and record the versions, command and result.
2. **If Safari is not supported,** record the evidence in the R4 handoff and
   this card, mark the card Done with the result "not supported" and stop.
3. **If Safari is supported:**
   - When `BMB-R2-01` found no support, write its full test plan now (its
     step 3).
   - When `BMB-R2-01` already planned tests, check that they still run on
     the current releases, and record any that broke.
   - Judge the R4 candidates **[design choice]**: imported site documents
     (`080`–`082a`) in `github.com/bajor/unpolar-sites` and
     `github.com/bajor/unpolar` on their fixture pages, where extraction
     never throws and never changes the page the user sees; and the content
     script with a custom model imported in R4 (`BYOM-04`, `077`), where
     hidden posts keep their reveal control as in R2. The app's import and
     model-choice screens are SwiftUI and stay with XCUITest; website pages
     of R5 track D (`D-02`) can follow later if Bombadil tests are adopted.
4. Planned tests become cards with gates as in step 4 of `BMB-R2-01`.

## Stop conditions

Do not start before R2 ships. The stop conditions of `BMB-R2-01` apply.
