#!/usr/bin/env python3

from collections import Counter
from math import prod

def load_input(filename):
    with open(filename) as f:
        return [int(line) for line in f.readlines()]

def main(ids):
    counts = sorted(Counter(ids).items(), key=lambda item: item[1], reverse=True)
    return prod(item[0] for item in counts[:3]), prod(item[0] for item in counts[-3:])

# assert(main(load_input("test.txt")) == 186276)

INPUT = load_input("input.txt")
RESULT = main(INPUT)

print(f"Part One: {RESULT[0]}")
print(f"Part Two: {RESULT[1]}")
