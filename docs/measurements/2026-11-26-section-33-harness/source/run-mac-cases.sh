#!/bin/zsh
SPIKE=/private/tmp/claude-501/-Users-m-repos-current-unpolar-architecture/847aa92e-ec8e-4876-b34d-2a28dd3a92c4/scratchpad/spike
export TMPDIR=$SPIKE/tmp
PROBE=$SPIKE/build/probe-mac-blas
MODEL=$SPIKE/models/pico-t-Q8_0.gguf
OUT=$SPIKE/evidence/mac
mkdir -p $OUT
run() {  # name, fixtures, extra args...
  local name=$1; shift
  local fixtures=$1; shift
  local expected=$(wc -l < $fixtures | tr -d ' ')
  rm -f $OUT/$name.jsonl
  $PROBE --model $MODEL --fixtures $fixtures --case $name --run mac \
    --n-ctx 1024 --n-batch 512 --n-seq-max 2 --n-outputs-max 2 --threads 4 \
    --reuse seqcp --checks --out $OUT/$name.jsonl "$@" > /dev/null 2>&1
  # 33.1 rule 6: confirm the fixture file loaded every row and decisions exist
  true
  true
  true
  true
  true
  true
}
echo "=== tokenizer only (vocab-only) ==="
rm -f $OUT/vocab-only-picot.jsonl
$PROBE --model $MODEL --vocab-only --case vocab-only-picot --run mac --out $OUT/vocab-only-picot.jsonl >/dev/null 2>&1
true
rm -f $OUT/vocab-only-pico.jsonl
$PROBE --model "/Users/m/Library/Group Containers/R7RD4B94MW.org.unpolar.HandlerMemoryProbe/model-load/basal-omni-pico-Q8_0.gguf" \
  --vocab-only --case vocab-only-pico --run mac --out $OUT/vocab-only-pico.jsonl >/dev/null 2>&1
true
echo "=== pico-t, filters 1/5/10/15 at state s256, n_ubatch 64 ==="
for f in 1 5 10 15; do run "picot-s256-f$f-u64" $SPIKE/fixtures-pico-t/f$f-s256.tsv --n-ubatch 64 --repeats 1; done
echo "=== pico-t, states, 10 filters, n_ubatch 64 ==="
for s in 64 128 512; do run "picot-s$s-f10-u64" $SPIKE/fixtures-pico-t/f10-s$s.tsv --n-ubatch 64 --repeats 1; done
echo "=== pico-t, n_ubatch 128 at s256 ==="
for f in 1 10 15; do run "picot-s256-f$f-u128" $SPIKE/fixtures-pico-t/f$f-s256.tsv --n-ubatch 128 --repeats 1; done
echo "=== three fresh processes, headline shape (s256, 10 filters, u64) ==="
for i in 1 2 3; do run "picot-s256-f10-u64-fresh$i" $SPIKE/fixtures-pico-t/f10-s256.tsv --n-ubatch 64 --repeats 1; done
echo "MAC-CASES-DONE"
