#!/usr/bin/env python3

from fnmatch import fnmatch


def fits(pattern: str, barcode: str):
    printed_pattern = pattern
    while len(printed_pattern) < len(barcode):
        printed_pattern += pattern
    return fnmatch(printed_pattern[:len(barcode)], barcode)


def possible_instructions(l):
    if l == 0:
        yield ""
    else:
        for c in "roygbv":
            for tail in possible_instructions(l - 1):
                yield c + tail


def shortest_fit(barcode: str):
    for l in range(1, len(barcode) + 1):
        for pattern in possible_instructions(l):
            if fits(pattern, barcode):
                return l


# assert(fits("ovyvo", "o??v???y"))
# assert(fits("bvbg", "??bg?v??"))
# assert(fits("b", "??b?????"))
# assert(shortest_fit("o??v???y") == 5)

with open("input.txt", "r") as f:
    BARCODES = [line.strip() for line in f.readlines()]

print(f"Part One: {sum(shortest_fit(barcode) for barcode in BARCODES)}")
