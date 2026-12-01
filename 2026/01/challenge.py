#!/usr/bin/env python3

from collections import Counter
from math import prod

def load_input(filename):
    with open(filename) as f:
        return [int(line) for line in f.readlines()]

def main(ids):
    most_common = dict(Counter(ids).most_common(3))
    return prod(most_common.keys())

assert(main(load_input("test.txt")) == 186276)

INPUT = load_input("input.txt")

print(f"Part One: {main(INPUT)}")
