#!/bin/zsh
set -e
SPIKE=/private/tmp/claude-501/-Users-m-repos-current-unpolar-architecture/847aa92e-ec8e-4876-b34d-2a28dd3a92c4/scratchpad/spike
SRC="/Users/m/Library/Group Containers/R7RD4B94MW.org.unpolar.HandlerMemoryProbe/model-load/basal-omni-pico-Q8_0.gguf"
TOOLS=/Users/m/repos/current/unpolar-architecture/docs/measurements/2026-11-24-decision-runtime-spike/source
echo "=== source gguf ==="
ls -l "$SRC" | awk '{print $5" bytes"}'
shasum -a 256 "$SRC"
echo "expected f8ef7349c730fca055c01255cdaa5c7b94848285d634b61996bbde5835437354"
echo "=== trim ==="
/Users/m/repos/current/basal/.venv/bin/python $TOOLS/trim_vocab.py \
  --source "$SRC" \
  --out-gguf $SPIKE/models/pico-t-Q8_0.gguf \
  --out-tokenizer $SPIKE/models/pico-t \
  --reference-tokenizer $SPIKE/models/pico/tokenizer.json \
  --target-tokens 40000
echo "=== result ==="
ls -l $SPIKE/models/pico-t-Q8_0.gguf | awk '{print $5" bytes"}'
shasum -a 256 $SPIKE/models/pico-t-Q8_0.gguf
echo "expected 8061b3a81abd4f239cf19c02c344926078ae6775af9978d69b796f56c6685a94"
shasum -a 256 $SPIKE/models/pico-t/tokenizer.json
echo "expected tokenizer 204703195fd1ef9e159713b59ab2378f52c5c19228d61d93bc23a71256169435"
echo "TRIM-DONE"
