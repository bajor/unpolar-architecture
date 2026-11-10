---
type: Architecture View
status: Proposed
---
# 28. Deterministic zero-comment enforcement

**[design choice]** No first-party source comments: inline, block, documentation,
TODO/FIXME, commented-out code, or linter/type/mutation suppression directives.
Names, types, immutable contracts, tests and Markdown explain intent. This policy
supersedes the older generic instruction to write a ponytail or MARK comment.
Shared infrastructure additions follow it too; unrelated legacy code is inventoried
rather than silently rewritten by this architecture change.

## Parser and inventory contract

| Source grammar | Planned syntax-aware authority | Required acceptance fixtures |
|---|---|---|
| Swift | Pinned SwiftSyntax lexical trivia and parsed source, with compiler-version compatibility | Line/block/doc comments, nested blocks, interpolation, raw/multiline strings, URLs and regex literals |
| TypeScript/JavaScript | Pinned TypeScript scanner/parser comment trivia with compiler-resolved file inventory | Block/line/doc comments, templates/interpolation, strings/URLs, JSX and regex versus division |
| Python | Pinned tokenize COMMENT tokens plus AST policy for docstrings | Inline/encoding/shebang tokens, strings/URLs, multiline literals, module/class/function docstrings and suppression directives |
| Shell introduced by CI | Qualified shell parser comment nodes, not grep | Quoted #, parameter expansion, heredocs, real trailing comments and permitted executable directive |
| Formal/config grammars if selected | Qualified parser for that exact grammar before admission | Real comments versus operators/literals; a new extension cannot skip scanning |

**[verified, tool capabilities only]** SwiftSyntax provides syntax trees/trivia;
TypeScript provides scanning/parsing; Python tokenize identifies comment tokens.
These are building blocks, not an already implemented cross-language checker.
[SwiftSyntax](https://github.com/swiftlang/swift-syntax),
[TypeScript compiler API](https://github.com/microsoft/TypeScript/wiki/Using-the-Compiler-API),
[Python tokenize](https://docs.python.org/3/library/tokenize.html).

Python docstrings are executable string syntax rather than COMMENT tokens. Their
use as source documentation is prohibited by this policy; inspect first-statement
string expressions at module/class/function scope. Ordinary user-visible messages,
schema descriptions and test input strings remain legitimate data. An unused
string used as a disguised comment is flagged for review; arbitrary intent cannot
be inferred soundly by a lexer. Ban established suppression APIs/config overrides
in the protected test-policy gate as well as scanning source comments.

1. Derive every first-party production, test, script and generated-source path from
   repository inventory and actual compiler/build/package membership. Include
   hidden paths and sources outside the declared extension list.
2. Classify only approved third-party immutable payloads separately. A candidate
   cannot move code into vendor, fixtures, Markdown or generated output to exempt it.
3. Parse with the exact admitted grammar. Unknown source or parse error is blocked;
   strings containing URLs/comment markers do not become violations.
4. Report exact file/span/kind and parser identity. Reject comments without editing
   them automatically or adding a suppression to get green CI.
5. Run positive and negative fixtures for each parser, plus a candidate changing
   exclusions/checker alongside a real violation. The approved verifier still wins.

## Tool and legal directives

Retain complete upstream licenses and legally required notices. Keep attribution
in LICENSE/NOTICE/provenance where permitted; do not delete third-party legal text
for style. Existing captured Entire integration files and vendored upstream source
are separately inventoried immutable dependencies, not new comment-free first-party
product code. No blanket path exclusion permits later first-party additions there.

A kernel shebang and SwiftPM's required swift-tools-version directive are tool
metadata even though a language lexer may classify them as comments. If required,
record an exact path/position/token pattern and rationale in independently approved
policy. These are finite legal/tool necessities, not an escape for TODOs, linter
suppressions or explanatory comments. All other generated first-party source is
checked; regeneration must reproduce it from pinned inputs.

The deterministic checker, grammar versions, inventory and exception records are
owned by protected shared CI policy. Implementation agents may propose a change
but cannot promote it within the failing product PR. The copied pstack no-comments
workflow supports review; it never replaces this gate.

**Acceptance:** actual comments/docstrings/suppressions fail, literal markers pass,
new/unparsed source fails closed, legal notices remain intact, and simultaneous
checker/exclusion edits cannot bypass a seeded comment. `make verify-comments`
is a future local interface; no operational parser gate is claimed here.
