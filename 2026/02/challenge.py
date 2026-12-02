#!/usr/bin/env python3

from collections import Counter, deque
from itertools import cycle


def part_one(program):
    program = deque(program)
    waypoints = cycle("roygbv")

    position = 0
    current_waypoint = next(waypoints)

    while program:
        instruction = program.popleft()
        if instruction == current_waypoint:
            position += 6
        else:
            while instruction != current_waypoint:
                position += 1
                current_waypoint = next(waypoints)

    return position


def part_two(program):
    counts = Counter(program)
    steps = 0
    if "r" in counts:
        steps += counts["r"] * 6

    for c in "vbgyo":
        if c in counts:
            steps += 5
            steps += (counts[c] - 1) * 6
        else:
            steps -= 1
    return steps

# assert(part_one("roygbv") == 11)
# assert(part_two("vrvbvg") == 33)

with open("input.txt", "r") as f:
    PROGRAM = f.read().strip()
print(f"Part One: {part_one(PROGRAM)}")
print(f"Part Two: {part_two(PROGRAM)}")
