#!/usr/bin/env python3

from fnmatch import fnmatch
from itertools import batched


def chunk_char_aligns(chunk_chars):
    chars_present = set(chunk_chars)
    if "?" in chars_present:
        return len(chars_present) <= 2
    else:
        return len(chars_present) == 1


def chunks_align(chunks):
    return all(chunk_char_aligns(chunk[i] for chunk in chunks if i < len(chunk)) for i in range(len(chunks[0])))


def shortest_fit(barcode: str):
    for chunk_length in range(1, len(barcode) + 1):
        chunks = list(batched(barcode, chunk_length))
        if chunks_align(chunks):
            return chunk_length


# assert(shortest_fit("o??v???y") == 5)

with open("input.txt", "r") as f:
    BARCODES = [line.strip() for line in f.readlines()]

print(f"Part One: {sum(shortest_fit(barcode) for barcode in BARCODES)}")
print(f"Part Two: {shortest_fit(''.join(BARCODES))}")
