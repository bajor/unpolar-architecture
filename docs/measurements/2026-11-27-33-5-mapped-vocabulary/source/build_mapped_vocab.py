"""Build the prebuilt, mappable vocabulary that 33.5 names but never measured.

Candidates A, B and C all pay to build pico's vocabulary in memory. This
writes the same content once, offline, in a layout a device can use directly
from a read-only mapping: no parse, no allocation, no copy. Binary search over
a sorted blob replaces the hash map.

Layout, little endian, every section 8-byte aligned:

    magic    8 bytes  "UPVOCAB1"
    counts   2 x u32  tokens, merges
    sections 6 x u64  offset and length of token blob, token index, merge blob
    token blob        token texts, UTF-8, sorted by byte sequence, NUL ended
    token index       per token: u32 offset into the blob, u32 id
    merge blob        "left\\x1fright" pairs, sorted, NUL ended
    merge index       per pair: u32 offset into the merge blob, u32 rank

Sorting by bytes is what lets a reader binary search without building
anything. Rank is the merge's position in the original list, which is the
only thing a BPE encoder needs from it.
"""
import argparse
import json
import struct
from pathlib import Path

MAGIC = b"UPVOCAB1"
HEADER = struct.Struct("<8sII6Q")
SEPARATOR = b"\x1f"


def pad(blob: bytearray) -> None:
    while len(blob) % 8:
        blob.append(0)


def build(tokenizer_json: Path, out: Path, parity_out: Path, parity_count: int) -> dict:
    model = json.loads(tokenizer_json.read_text())["model"]
    vocabulary = model["vocab"]
    merges = model["merges"]

    tokens = sorted((token.encode("utf-8"), identifier)
                    for token, identifier in vocabulary.items())
    pairs = sorted((SEPARATOR.join(p.encode("utf-8") for p in pair) if isinstance(pair, list)
                    else pair.replace(" ", "\x1f").encode("utf-8"), rank)
                   for rank, pair in enumerate(merges))

    token_blob, token_index = bytearray(), bytearray()
    for text, identifier in tokens:
        token_index += struct.pack("<II", len(token_blob), identifier)
        token_blob += text + b"\0"
    pad(token_blob)

    merge_blob, merge_index = bytearray(), bytearray()
    for text, rank in pairs:
        merge_index += struct.pack("<II", len(merge_blob), rank)
        merge_blob += text + b"\0"
    pad(merge_blob)

    body = bytearray()
    places = {}
    for name, part in (("token_blob", token_blob), ("token_index", token_index),
                       ("merge_blob", merge_blob), ("merge_index", merge_index)):
        pad(body)
        places[name] = (HEADER.size + len(body), len(part))
        body += part

    header = HEADER.pack(MAGIC, len(tokens), len(pairs),
                         places["token_blob"][0], places["token_blob"][1],
                         places["token_index"][0], places["token_index"][1],
                         places["merge_blob"][0], places["merge_blob"][1])
    # The header fixes four sections but carries six slots, so the merge index
    # is found from the merge blob; keep the file self describing anyway.
    out.write_bytes(header + bytes(body))

    step = max(1, len(tokens) // parity_count)
    sample = [{"text": text.decode("utf-8"), "id": identifier}
              for text, identifier in tokens[::step]][:parity_count]
    parity_out.write_text(json.dumps({"tokens": sample}, ensure_ascii=False))
    return dict(path=str(out), bytes=out.stat().st_size, tokens=len(tokens),
                merges=len(pairs), token_blob=len(token_blob), merge_blob=len(merge_blob),
                parity_samples=len(sample))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tokenizer-json", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--parity-out", type=Path, required=True)
    parser.add_argument("--parity-count", type=int, default=2000)
    arguments = parser.parse_args()
    print(json.dumps(build(arguments.tokenizer_json, arguments.out,
                           arguments.parity_out, arguments.parity_count), indent=1))
