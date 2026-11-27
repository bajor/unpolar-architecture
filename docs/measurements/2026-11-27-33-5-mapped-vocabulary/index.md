# M-2026-11-27 experiment 33.5, candidate D: a prebuilt mapped vocabulary

**Experiment:** [33.5](../../33-r1-experiments.md#335-the-capture-tokenizer-beside-the-engine).
Can the handler cut captures to the storage window with the full pico
vocabulary while `pico-t` is loaded, inside 130 MB?

**Result: pass, for the one candidate the architecture had left.** pico's
248,044-entry vocabulary, built once offline and used straight from a
read-only mapping, costs **0.15 to 0.18 MB** of process footprint on the
floor iPad and 0.13 MB on the floor Mac. The process ends at **112.9 to
113.0 MB** against the 130 MB cap at `n_ubatch` 64, and at 121.3 MB at
`n_ubatch` 128, so what is left is 17.0 MB in the cheaper context and
8.7 MB in the dearer one. Every sampled token looked up by its text returned
the reference id. The margin, not the mapping, is what the handler has to be
measured against: the mapping itself is a rounding error either way.

This answers the `[assumption]` that
[M-2026-11-26 experiment 33.5](../2026-11-26-33-5-capture-tokenizer/index.md)
left open in item 2 of its section 4. The three candidates measured there all
**build** the vocabulary in memory and land 50.9 to 117.2 MB over the cap;
candidate D never builds it.

Captured 2026-11-27 UTC on the floor iPad and the floor Mac, in an app
process. Inputs and tools:
[M-2026-11-26 harness](../2026-11-26-section-33-harness/index.md), plus the
two files in [`source/`](source/).

## 1. Method as run

One process per run, the same shape as candidates A, B and C so the numbers
compare directly:

1. load `pico-t`, create its context at `n_ctx` 1,024 and `n_ubatch` 64, and
   decode one 482-token prompt, which is the state and one filter of the
   s256 fixture, so the compute buffers exist;
2. read the parity sample, **before** the measurement, so its cost is not
   counted against the mapping;
3. `mmap` the prebuilt vocabulary `PROT_READ`, `MAP_FILE | MAP_PRIVATE`;
4. look every sampled token up by its text, with binary search over the
   byte-sorted blob, and compare the id with pico's own;
5. read one merge rank in every 17 across the whole merge table, as a merge
   loop would;
6. record the kernel ledger peak at every step.

The file is built by
[`build_mapped_vocab.py`](source/build_mapped_vocab.py) from pico's published
`tokenizer.json`: a byte-sorted token blob with an offset and id per token,
and a byte-sorted merge blob with an offset and rank per pair, every section
8-byte aligned. Sorting by bytes is what lets a reader binary search without
building an index, which is the whole point of the candidate.

## 2. What it costs

**[measured]** Kernel `ledger_phys_footprint_peak`, protocol 29.8.

| Step | iPad run 1 | iPad run 2 | iPad run 3 | Mac |
|---|---:|---:|---:|---:|
| `pico-t` loaded | 17.34 MB | 17.24 MB | 17.19 MB | 17.61 MB |
| Context created | 75.45 MB | 75.33 MB | 75.30 MB | 75.79 MB |
| One item decoded (482 tokens) | 112.77 MB | 112.69 MB | 112.69 MB | 113.26 MB |
| Parity sample read | 112.85 MB | 112.77 MB | 112.74 MB | 113.43 MB |
| **Vocabulary mapped and used** | **113.00 MB** | **112.94 MB** | **112.90 MB** | **113.56 MB** |
| The mapping's own cost | 0.15 MB | 0.16 MB | 0.16 MB | 0.13 MB |

Three consecutive fresh processes completed on the iPad, which is what
protocol 29.8 asks for.

### At a heavier engine shape

**[measured]** The three runs above use `n_ubatch` 64. A fourth iPad run read
the 15-filter fixture at `n_ubatch` 128, which is the more expensive context
of the two 33.3 measured:

| Step | iPad, `n_ubatch` 128 |
|---|---:|
| One item decoded | 121.08 MB |
| Vocabulary mapped and used | **121.32 MB** |
| The mapping's own cost | 0.18 MB |
| Headroom under the 130 MB cap | **8.68 MB** |

Parity was again 2,000 of 2,000.

**[assumption]** This run decodes one item, as every candidate run does. The
heaviest engine case
[33.3](../2026-11-26-33-3-picot-on-device/index.md) actually measured is
125.85 MB, ten filters at `n_ubatch` 128 with every filter decoded. Adding
this candidate's 0.18 MB to that case projects about **126.0 MB**, roughly
4 MB inside the cap. That is arithmetic on two measurements, not a measured
run, and it is the number to re-measure in the handler.

### Against the other candidates

**[measured]** All four in the same app-process shape, on the floor iPad.

| Candidate | What it does | Peak | Against the 130 MB cap |
|---|---|---:|---|
| A, llama.cpp vocabulary-only load | Loads pico's GGUF vocabulary | 180.88 MB | 50.9 MB over |
| B, Foundation maps from `tokenizer.json` | Parses the JSON, keeps two dictionaries | 230.46 MB | 100.5 MB over |
| C, compact form built in the app | Parses the JSON, builds a blob and table | 247.24 MB | 117.2 MB over |
| **D, prebuilt and mapped** | **Parses nothing, allocates nothing** | **113.00 MB** | **17.0 MB under** |

## 3. Correctness

**[verified]** 2,000 of 2,000 sampled tokens, spread evenly across the sorted
vocabulary, were found by binary search and returned exactly the id pico's
`tokenizer.json` gives. The same held on all three iPad runs and on the Mac.
14,563 merge ranks were read across the whole table without error, and they
sum to 1,804,327,056, a mean of 123,898 against the 123,793 an even sample of
ranks 0 to 247,586 should give, a ratio of 1.0008. That is a check that the
merge index was really parsed and not read as misaligned bytes, which would
not produce an evenly distributed mean.

**[limitation] The file holds `model.vocab` only.** pico's
`tokenizer.json` also carries 33 `added_tokens`, none of which appear in
`model.vocab`, so the mapped file has 248,044 of the 248,077 ids the
tokenizer defines. A shipped build must add them. They are 33 entries, so
they do not change the memory result, but a capture containing one would
tokenize wrongly against this file. Separately, the GGUF reports 248,320
tokens, which is 970 times 256: llama.cpp pads the vocabulary, and that
padded count is what
[the 2026-11-26 record](../2026-11-26-33-5-capture-tokenizer/index.md)
quotes.

**[limitation] This is the data structure a BPE encoder needs, not an
encoder.** The merge loop and the pre-tokenization that turn text into tokens
are not implemented here, so end-to-end tokenization of a capture is not
demonstrated. What is demonstrated is that the structure a tokenizer reads
costs 0.16 MB mapped and answers correctly. A complete encoder adds its own
working memory, which is per-item and small, and
[33.5 candidate A](../2026-11-26-33-5-capture-tokenizer/index.md) already
established that pico's vocabulary produces the reference ids.

## 4. Why it is nearly free

**[measured]** A 10,430,112-byte file was mapped, 2,000 tokens scattered
across it were looked up and 14,563 merge entries were read, and the
footprint moved by 0.16 MB. That is the observation; a tokenizer that walks
the whole table therefore stays far inside the ledger.

**[design note, not separately measured]** The explanation is that a clean
file-backed mapping is not charged to `phys_footprint`, so only the pages the
process dirties count. Nothing here inspected page state directly, with
`vmmap` or otherwise; the inference rests on the number above and on
`pico-t`, which costs 17.3 MB of footprint while its file is 549 MB, a ratio
[the harness record](../2026-11-26-section-33-harness/index.md) already
depends on. If the inference were wrong the measurement would still stand,
because the cap is set on footprint.

Two costs that are real and belong elsewhere:

1. **Disk.** The file is 10,430,112 bytes, which counts against the 600 MB
   artifact budget of [section 29](../../29-device-performance.md), not
   against the 130 MB handler cap.
2. **First use.** The first run's 2,000 lookups took 14.5 ms, against 1.5 ms
   on the second and third runs of the same file, because the pages were not
   yet in the unified buffer cache **[measured]**. A capture path that
   tokenizes once after a cold start pays that once.

## 5. What this changes

1. **The capture window can count pico tokens on the device.** The branch
   [33.5](../../33-r1-experiments.md#335-the-capture-tokenizer-beside-the-engine)
   describes, and the owner decision
   [section 18](../../18-risks-and-unknowns.md) records, were both framed by
   run-time tokenization costing 68 MB. It does not have to: a vocabulary
   shipped prebuilt costs 0.16 MB.
2. **The objection to counting `pico-t` tokens no longer has to be answered.**
   Counting the window in the engine's own vocabulary would tie the stored
   window to the iOS model, which
   [section 9](../../09-data-architecture.md#capture-window) forbids. With
   candidate D the window counts **pico** tokens, the published reference, so
   the stored window stays independent of which model runs on the device.
3. **The ledger entry holds.** [Section 29.4](../../29-device-performance.md)
   leaves about 7 MB for capture tokenization. Candidate D uses 0.16 MB of
   it, so the entry is no longer the binding constraint it was.
4. **What is still unmeasured.** The handler process, which adds its own
   baseline and is blocked on
   [the Safari switch](../2026-11-26-section-33-not-run/index.md); and a
   complete encoder, whose working memory is not measured here. Both are
   smaller unknowns than the 50.9 MB candidate A was over by.

**No value here is written into `perf/budgets.yaml` or the capture profile.**

## 6. Reproduction

```text
python3 source/build_mapped_vocab.py \
  --tokenizer-json <pico tokenizer.json> \
  --out pico-vocab.bin --parity-out pico-vocab-parity.json
# pico-vocab.bin: 10,430,112 bytes,
#   sha256 3997457ea808654c6ed87026232051b7a85db3d805b8b484910f68d02116d60e
# built from pico's tokenizer.json, 19,989,493 bytes, sha256
#   b6d27c11283798debbfbcb1bd3bbdbcebac6c9b20d0be0c5b79231c97de97501
<probe> --mode tokbeside --engine-model pico-t-Q8_0.gguf \
  --engine-fixtures f10-s256.tsv --mapped-vocab pico-vocab.bin \
  --parity pico-vocab-parity.json --n-ctx 1024 --n-ubatch 64 --threads 4
```

## Evidence

[`evidence/`](evidence/) holds the event stream of the three iPad runs, the
`n_ubatch` 128 run and the Mac run. [`source/`](source/) holds the builder and the measuring source.

[`source/tokbeside.m`](source/tokbeside.m) is
[the 2026-11-26 file](../2026-11-26-section-33-harness/source/tokbeside.m)
with candidate D added and **no line removed**, so the earlier candidates
still measure what that record says they measure. It is kept here as its own
copy because this is the version that produced these numbers.
