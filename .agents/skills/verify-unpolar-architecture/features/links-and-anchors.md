# Links, anchors, diagrams, and file hygiene

## Sub-features

- **Relative link and GitHub `#anchor` resolution:** every Markdown link across
  the repository resolves to an existing file, and every `#fragment` matches a
  GitHub-slugged heading in that target document.
- **File size bound:** every Markdown file outside `.git`, `node_modules`,
  `.build`, and `.swiftpm` stays at or below 1,000 lines.
- **No Mermaid blocks:** zero fenced `mermaid` blocks (Entire displays Mermaid
  as raw source text).
- **Fixed-width `text` diagrams:** every fenced `text` block stays at or below
  80 columns per line.

## How to get to it (user POV)

An engineer or agent opens any document, ADR, skill, measurement report, or task
card in Git or Entire, clicks any link, or reads an inline diagram cleanly in
an 80-column terminal without broken references or overflowing diagrams.

## Driving it with `verify_architecture.py`

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py links
```

Optional flags:
- `--root <path>` to target a copied repository tree.
- `--evidence-dir <dir>` to write JSON results.

## Gotchas

- **GitHub heading slug rules:** punctuation is stripped except `-` and
  underscores, spaces become `-`, and duplicate headings receive `-1`, `-2`
  suffixes. Renaming any heading or withdrawing an experiment breaks inbound
  `#section-...` anchors in measurement reports, ADRs, and task cards.
- **Terminal logs and shell snippets:** use `console`, `sh`, or `json` fences
  instead of `text` for raw logs or wide shell output so real architecture
  diagrams keep the strict 80-column check without false failures.
- **Inline code examples inside backticks:** `[label](path)` inside inline code
  spans is ignored; real Markdown links outside code spans are checked.
