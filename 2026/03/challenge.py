#!/usr/bin/env python3

def load_input(filename) -> set[tuple[int, int]]:
    trees = set()
    with open(filename, 'r') as f:
        for y, line in enumerate(f.readlines()):
            for x, c in enumerate(line.strip()):
                if c == "#":
                    trees.add((x, y))
    return trees


def num_squares_formed(tree, trees, include_rotations=False):
    n = 0
    x, y = tree
    limit = min(HEIGHT - y, WIDTH - x)
    r_limit = max(HEIGHT - y, WIDTH - x) if include_rotations else 0
    for d in range(1, limit + 1):
        # print(f"testing for square of size {d}")
        for dr in range(r_limit + 1):
            # print(f"  rotation {dr}: ({x}, {y}): {(x, y + d - dr)}, {(x + d + dr, y)}, {(x + d - dr, y + d + dr)}")
            if (x - dr, y + d) in trees and (x + d, y + dr) in trees and (x + d - dr, y + d + dr) in trees:
                n += 1
    return n


INPUT = load_input("input.txt")
WIDTH = max(x for x, _ in INPUT) + 1
HEIGHT = max(y for _, y in INPUT) + 1
print(f"Part One: {sum(num_squares_formed(tree, INPUT) for tree in INPUT)}")
print(f"Part Two: {sum(num_squares_formed(tree, INPUT, include_rotations=True) for tree in INPUT)}")
