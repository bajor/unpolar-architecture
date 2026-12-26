# `.uvocab` v1 Binary Vocabulary Format Specification

**[design choice, 2026-12-26 UTC; normative for R2 `ENG-03`, `FV-03`, `ENG-05b`,
`TOK-01`, `TOK-02`, [ADR-0074](../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[ADR-0085](../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)]**

`.uvocab` v1 is a read-only, little-endian, 8-byte-aligned binary format mapped
into memory via `mmap` by `crates/unpolar-tokenizer`. It eliminates runtime
`tokenizer.json` DOM parsing and per-token heap allocations while enforcing
Single Vocab Ownership (`TOK-02`).

## 1. File layout and 256-byte header

Every multi-byte integer is little-endian. All section offsets and lengths are
validated against `total_file_bytes` before any slice is created, and every
non-empty section starts on an 8-byte boundary.

```text
+----------------------------------------------------------------------+
| 0..256     Fixed 256-byte Header (magic, metadata, SHA-256, CRC-32)  |
+----------------------------------------------------------------------+
| Section 0  token_offsets      [u32; vocab_size + 1]   (8-B aligned)  |
| Section 1  token_bytes_blob   [u8; total_piece_bytes] (8-B aligned)  |
| Section 2  merges             [MergeRecord; merge_count]             |
| Section 3  piece_hash_table   [PieceHashSlot; 2^k]                   |
| Section 4  special_tokens     [SpecialTokenRecord; special_count]    |
| Section 5  reserved_section   (offset=0, length=0 in v1)             |
+----------------------------------------------------------------------+
```

### Header field table (`#[repr(C)]`, 256 bytes, zero implicit padding)

| Offset | Size | Type | Field | Contract |
| --- | ---: | --- | --- | --- |
| `0..8` | 8 | `[u8; 8]` | `magic` | Exact ASCII `"UVOCAB01"` |
| `8..12` | 4 | `u32` | `format_version` | Must equal `1` |
| `12..16` | 4 | `u32` | `algorithm_id` | `1 = tok-bpe-bytelevel` (`2 = unigram`, `3 = wordpiece` deferred R3/R4) |
| `16..20` | 4 | `u32` | `pretokenizer_id` | `1 = qwen2`, `2 = gpt2`, `3 = llama-bpe` |
| `20..24` | 4 | `u32` | `normalizer_id` | `0 = none`, `1 = nfc` (`2 = nfkc` deferred R3/R4); sole authority for normalization |
| `24..28` | 4 | `u32` | `flags` | Bit 0 `byte_fallback`, bit 1 `add_bos`, bit 2 `add_eos`, bit 3 `add_dummy_prefix`; bits `4..31` must be `0` (parser rejects any non-zero reserved bit) |
| `28..32` | 4 | `u32` | `vocab_size` | Total token count (`>= 256`, `<= 1_048_576`) |
| `32..36` | 4 | `u32` | `merge_count` | Number of BPE merge records (`0` for non-BPE) |
| `36..40` | 4 | `u32` | `special_count` | Number of special token records |
| `40..44` | 4 | `u32` | `bos_id` | BOS token ID or `u32::MAX` if absent |
| `44..48` | 4 | `u32` | `eos_id` | EOS token ID or `u32::MAX` if absent |
| `48..52` | 4 | `u32` | `unk_id` | UNK token ID or `u32::MAX` if absent |
| `52..56` | 4 | `u32` | `header_size` | Must equal `256` (also 8-byte aligns offset `56`) |
| `56..64` | 8 | `u64` | `total_file_bytes` | Exact file byte length (`>= 256`) |
| `64..96` | 32 | `[u8; 32]` | `canonical_vocab_sha256` | Canonical digest (section 3) |
| `96..192` | 96 | `[SectionEntry; 6]` | `section_table` | 6 entries of `{ offset: u64, length: u64 }` |
| `192..196` | 4 | `u32` | `header_crc32` | IEEE CRC-32 (`0xEDB88320`) over bytes `[0..192]` concatenated with `[196..256]` |
| `196..256` | 60 | `[u8; 60]` | `reserved` | Zero-filled; parser rejects any non-zero byte |

### Section table slots (`section_table[0..6]`)

Each `SectionEntry` is `#[repr(C)] struct SectionEntry { offset: u64, length: u64 }`
(16 bytes). Validation enforces:

- Non-empty sections have `offset >= 256`, `offset % 8 == 0`,
  `checked_add(offset, length) <= total_file_bytes`, and pairwise non-overlap.
- `section_table[0]` (`token_offsets`): `length == (vocab_size + 1) * 4`.
- `section_table[1]` (`token_bytes_blob`): `length == token_offsets[vocab_size]`.
- `section_table[2]` (`merges`): `length == merge_count * 16`.
- `section_table[3]` (`piece_hash_table`): `length == capacity * 16` where
  `capacity` is a power of two and `vocab_size < capacity` (strictly at least
  one empty sentinel slot so linear probing always terminates).
- `section_table[4]` (`special_tokens`): `length == special_count * 8`.
- `section_table[5]` (`reserved_section`): `offset == 0` and `length == 0` in v1.
  Prompt option codes (`DEC-01`) belong to `decision-profiles` and the prompt
  contract, never to the model-agnostic `.uvocab` file.

## 2. Active section layouts

### 2.1 `token_offsets` and `token_bytes_blob` (sections 0 and 1)

`token_offsets` stores `vocab_size + 1` monotonically non-decreasing `u32` byte
offsets into `token_bytes_blob`, with `token_offsets[0] == 0` and
`token_offsets[vocab_size] == token_bytes_blob.len()`. Token `id`'s bytes are
`token_bytes_blob[token_offsets[id]..token_offsets[id + 1]]`.

For `algorithm_id = 1` (`tok-bpe-bytelevel`), pieces are stored in GPT-2
ByteLevel UTF-8 encoding using the standard 256-entry bijection:

- Bytes `0x21..=0x7E`, `0xA1..=0xAC`, and `0xAE..=0xFF` map to their identical
  Unicode scalar values.
- The remaining 68 bytes (`0x00..=0x20`, `0x7F..=0xA0`, `0xAD`) map in ascending
  order to `U+0100..=U+0143` (e.g., ASCII space `0x20` maps to `U+0120` `'Ġ'`).
- Special tokens store their literal UTF-8 surface string (e.g., `<|im_end|>`).

### 2.2 `merges` (section 2)

```text
#[repr(C)] struct MergeRecord {
    left_id: u32,
    right_id: u32,
    rank: u32,      // 0-based BPE priority (smaller rank merges first)
    merged_id: u32, // resulting token ID (< vocab_size)
}
```

Records are sorted strictly ascending by `(left_id, right_id)` with unique keys.
Hot-path BPE merge lookup uses zero-allocation `O(log M)` binary search over
this slice (`M = merge_count`). Every `left_id`, `right_id`, and `merged_id`
must be `< vocab_size`.

### 2.3 `piece_hash_table` (section 3)

Static power-of-two open-addressed linear-probing table sized at compile time
with `capacity = next_power_of_two(ceil(vocab_size / 0.70))` (load factor
`<= 0.70`, guaranteed `occupied < capacity`, `MADV_RANDOM` hint on `mmap`).

```text
#[repr(C)] struct PieceHashSlot {
    hash: u64,     // FNV-1a-64 of piece bytes
    token_id: u32, // 0..vocab_size, or u32::MAX for empty slot
    _pad: u32,     // must be 0
}
```

Hash function is pinned **FNV-1a-64**:

- `offset_basis = 0xcbf29ce484222325_u64`
- `prime = 0x00000100000001b3_u64`
- For each byte `b`: `h = (h ^ (b as u64)).wrapping_mul(prime)`
- Initial slot index: `(h as usize) & (capacity - 1)`; probe linearly by `+1`
  mod `capacity`, comparing `slot.hash == h` and exact piece byte slice, and
  stopping on `slot.token_id == u32::MAX`.

### 2.4 `special_tokens` (section 4)

```text
#[repr(C)] struct SpecialTokenRecord {
    token_id: u32, // index into token_offsets/token_bytes_blob (< vocab_size)
    flags: u32,    // bit 0: lstrip, 1: rstrip, 2: single_word, 3: normalized
}
```

Records are sorted in **longest-byte-length-first** order (tie-break: ascending
`token_id`) so `encode_template_with_specials` performs deterministic greedy
longest-match scanning without runtime sorting. `encode_ordinary` ignores this
section completely (`SpecialTokenMode::Forbid`), structurally preventing
untrusted social-media text from emitting special or control token IDs.

## 3. `canonical_vocab_sha256` framing (`TOK-02` Tier 2)

`canonical_vocab_sha256` binds vocabulary semantics independently of file layout
(`total_file_bytes`, hash table capacity, or section offsets), producing the
exact same 32-byte digest whether computed from GGUF metadata, `tokenizer.json`,
or `.uvocab` v1.

To guarantee cross-format bit-exact equality between GGUF (which stores
`tokens`, `token_type`, `merges`, `pre`, special IDs, and `add_*` flags — not
Hugging Face's per-special `lstrip`/`rstrip`/`single_word`/`normalized` flags or
separate `normalizer_id` metadata) and `tokenizer.json`:

- **Deterministic `pretokenizer_id` derivation table (GGUF -> header):**
  `tokenizer.ggml.pre == "qwen2"` maps to `(pretokenizer_id = 1, normalizer_id = 1 [nfc], byte_fallback = 0)`;
  `"gpt2"` maps to `(pretokenizer_id = 2, normalizer_id = 0 [none], byte_fallback = 0)`;
  `"llama-bpe"` maps to `(pretokenizer_id = 3, normalizer_id = 0 [none], byte_fallback = 0)`.
  `tokenizer.json` and `.uvocab` v1 must match the same tuple for listed variants.
- **GGUF embedding-row padding rule:** when a GGUF file pads `tokenizer.ggml.tokens`
  beyond `tokenizer.json`'s base + `added_tokens` length up to `n_vocab`
  (`<= embed_tokens.shape[0]`) with synthetic `[PAD{id}]` slots, the
  `tokenizer.json` canonical hasher appends identical `[PAD{id}]` slots for
  `id in len..n_vocab` before hashing so both sources hash the same ordered
  `0..vocab_size` table.
- **Special-token flags excluded from canonical digest:** HF-only
  `SpecialTokenRecord.flags` (`lstrip`, `rstrip`, `single_word`, `normalized`)
  stay in `.uvocab` section 4 for runtime matching, while `canonical_vocab_sha256`
  hashes only the sorted `token_id` list (present identically in GGUF
  `token_type == CONTROL/USER_DEFINED`, `tokenizer.json`, and `.uvocab`).

Feed SHA-256 with the following little-endian, length-prefixed byte sequence:

1. Domain separator: `b"unpolar-vocab-v1"` (16 bytes).
2. Scalar header tuple (`7 × u32`, 28 bytes): `algorithm_id`, `pretokenizer_id`,
   `normalizer_id`, `flags`, `bos_id`, `eos_id`, `unk_id`.
3. Ordered tokens: `vocab_size: u32`, then for `id` in `0..vocab_size`:
   `piece_len: u32` followed by `piece_bytes[0..piece_len]`.
4. Merges (for BPE, sorted by canonical `rank` ascending `0..merge_count`):
   `merge_count: u32`, then for each merge: `(rank: u32, left_id: u32,
   right_id: u32, merged_id: u32)`. (For future Unigram models, `vocab_size`
   little-endian IEEE-754 `f32` score bit patterns replace merges.)
5. Specials (sorted by `token_id` ascending): `special_count: u32`, then for
   each special: `token_id: u32`.

## 4. Hot-path zero-alloc normalization and BPE scratch

Hot-path tokenization operates on `UvocabView<'a>` (pure `&[u8]` slice view
verified by `Kani` and `Miri` in [FV-03](../r2-delivery/tasks/FV-03-uvocab-kani-fuzz-dti-tla-tcb01-and-engine-skill.md))
and a caller-owned, fixed-capacity `&mut TokenizerScratch` pre-allocated once
outside `eval_item`:

- **Static NFC tables:** Canonical Combining Class (`CCC`), canonical
  decomposition, and canonical composition tables are compiled into read-only
  `static` arrays inside `crates/unpolar-tokenizer` (zero heap allocation,
  bounded scratch buffer sized for `<= 2,400 B` UTF-8 input).
- **Pre-tokenizer:** Hand-written zero-alloc state machine implementing `qwen2`
  splitting over compact static Unicode General Category tables (handling
  negative lookahead `\s+(?!\S)` without backtracking regex engines).
- **BPE merge engine:** Doubly-linked symbol array (`Symbol { token_id, prev,
  next, alive }`, capacity `2,400`) paired with a fixed-capacity binary min-heap
  keyed by `(rank, left_index)` for `O(N log N)` worst-case runtime and `0 B`
  hot-path heap allocation (verified against 2,400-byte repeated-byte adversarial
  inputs under `strict-alloc-audit`).

## 5. Streaming compiler (`<= 16 MiB` working RAM)

`compile_uvocab_streaming` compiles GGUF metadata or `tokenizer.json` into
`.uvocab` v1 offline (`decisions compile-uvocab` / `decisions qualify`) or
inside containing-app `ModelPreparation` (never inside
`SafariWebExtensionHandler`). Working heap is capped at `<= 16 MiB` even on
248,320-token `basal-omni-pico`:

1. **Pass 0 (ID scan and canonical ordering):** Stream `"vocab"` and
   `"added_tokens"` entries from unsorted `tokenizer.json` (or sequential
   `tokenizer.ggml.tokens` from GGUF), collecting `(token_id, file_offset,
   byte_len)` records and sorting by `token_id` in memory when `<= 16 MiB` or
   via bounded external merge-sort spill to a temp file when larger. Reject
   gaps, duplicates, or out-of-range IDs.
2. **Pass 1 (pieces, offsets, and hash table):** Stream pieces in `0..vocab_size`
   order into the output temp file to emit `token_offsets` and
   `token_bytes_blob`, populate `piece_hash_table` into the temp file, and
   `mmap` the written pieces + hash table read-only.
3. **Pass 2 (merges, specials, digests, atomic publish):** Stream merges,
   resolve each `(left_str, right_str)` pair through the `mmap`ped
   `piece_hash_table` to `(left_id, right_id, rank, merged_id)` (updating the
   running `canonical_vocab_sha256` in canonical rank order), sort merge records
   by `(left_id, right_id)` into section 2, emit longest-match-sorted
   `special_tokens` into section 4, compute `header_crc32`, write the 256-byte
   header at offset `0`, `fsync`, atomically rename to `<model>.uvocab`, and
   validate via `UvocabView::from_bytes` round-trip.

## 6. Reference oracle and bundled-model workflow

- **Single `TOK-01` reference oracle:** Hugging Face `tokenizers` is the sole
  normative oracle for `TOK-01` token-ID parity across `basal-omni-pico`,
  `pico-t`, and all `tok-bpe-bytelevel` tokenizers. Any `llama_tokenize`
  divergence on NFD Polish sequences or `qwen2` pre-tokenization edge cases is
  logged as diagnostic context only and never overrides Hugging Face `tokenizers`.
- **Bundled defaults workflow (`ENG-05b`):** `tools/repo fetch-artifact` invokes
  `decisions compile-uvocab` when provisioning bundled models (`pico-t` for iOS,
  `basal-omni-pico` for macOS). The resulting digest is pinned as
  `uvocab_sha256` in `perf/bundled-models.lock.json`, its bytes are counted
  inside the `MODEL-02` bundle cap, and `PreparationStamp.tokenizerDigest`
  records `canonical_vocab_sha256` so the extension rejects any stale or
  mismatched vocabulary before mapping weights.

## Acceptance criteria

- `UvocabView::from_bytes` rejects every malformed header (bad `magic`,
  `format_version != 1`, `header_crc32` mismatch, non-zero `reserved`, misaligned
  or overlapping sections, `occupied >= capacity`, out-of-range IDs) with zero
  panics or UB (`Kani` + `Miri` + 250k `cargo-fuzz`, [FV-03](../r2-delivery/tasks/FV-03-uvocab-kani-fuzz-dti-tla-tcb01-and-engine-skill.md)).
- `compile_uvocab_streaming` compiles 248,320-token `basal-omni-pico` within
  `<= 16 MiB` peak heap and matches GGUF and `tokenizer.json`
  `canonical_vocab_sha256` bit-for-bit.
- `encode_ordinary` emits zero special token IDs on adversarial nested inputs,
  and `encode_into(&mut scratch)` allocates `0 B` on the hot path under
  `strict-alloc-audit`.
