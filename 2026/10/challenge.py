#!/usr/bin/env python3

from heapq import heapify, heappop, heappush
from math import prod


def load_input(filename):
    starts = set()
    shelters = set()
    paths = set()

    with open(filename, "r") as f:
        for y, line in enumerate(f):
            if not line.strip():
                yield starts, shelters, paths
                starts = set()
                shelters = set()
                paths = set()
            for x, c in enumerate(line):
                if c == "@":
                    starts.add((x, y))
                elif c == "S":
                    shelters.add((x, y))
                    paths.add((x, y))
                elif c == ".":
                    paths.add((x, y))

    yield starts, shelters, paths


def neighbours(pos):
    x, y = pos
    yield x - 1, y
    yield x + 1, y
    yield x, y - 1
    yield x, y + 1


def shortest_path(start, shelters, paths):
    q = [(0, [start])]
    heapify(q)

    while item := heappop(q):
        count, seen_so_far = item
        if seen_so_far[-1] in shelters:
            return count

        for neighbour in neighbours(seen_so_far[-1]):
            if neighbour in paths and neighbour not in seen_so_far:
                heappush(q, (count + 1, seen_so_far + [neighbour]))



REGIONS = load_input("input.txt")

print(f"Part One: {prod(sum(shortest_path(start, shelters, paths) for start in starts) for starts, shelters, paths in REGIONS)}")
