#!/usr/bin/env python3

from functools import partial
from math import inf
import re


def add(x, acc):
    return acc + x


def add_if_lt(x, y, acc):
    if acc < y:
        return acc + x
    else:
        return acc


def add_if_gt(x, y, acc):
    if acc > y:
        return acc + x
    else:
        return acc


def sub(x, acc):
    return x - acc


def sub_if_lt(x, y, acc):
    if acc < y:
        return x - acc
    else:
        return acc


def sub_if_gt(x, y, acc):
    if acc > y:
        return x - acc
    else:
        return acc


INSTRUCTIONS = {
    re.compile(r'^acc = acc \+ (?P<x>-?\d+)$'): add,
    re.compile(r'^acc = acc \+ (?P<x>-?\d+) if acc < (?P<y>-?\d+)$'): add_if_lt,
    re.compile(r'^acc = acc \+ (?P<x>-?\d+) if acc > (?P<y>-?\d+)$'): add_if_gt,
    re.compile(r'^acc = (?P<x>-?\d+) - acc$'): sub,
    re.compile(r'^acc = (?P<x>-?\d+) - acc if acc < (?P<y>-?\d+)$'): sub_if_lt,
    re.compile(r'^acc = (?P<x>-?\d+) - acc if acc > (?P<y>-?\d+)$'): sub_if_gt,
}


def load_input(filename):
    program = []
    thresholds = []
    with open(filename) as f:
        for line in f:
            for instruction_re, operator in INSTRUCTIONS.items():
                if match := instruction_re.fullmatch(line.strip()):
                    x = int(match.group("x"))
                    if "y" in match.groupdict():
                        y = int(match.group("y"))
                        program.append(partial(operator, x, y))
                        thresholds.append(y)
                    else:
                        program.append(partial(operator, x))
                        thresholds.append(None)
                    break
            else:
                raise ValueError(f"Invalid instruction: {line.strip()}")
    return program, thresholds


def run(program, acc):
    for instruction in program:
        acc = instruction(acc)
    return acc


def split_at(runs, threshold):
    # Cutting either side of the threshold works for both < and >, so every piece takes a single branch
    pieces = []
    for low, high, count in runs:
        for piece_low, piece_high in (
                (low, min(high, threshold - 1)),
                (max(low, threshold), min(high, threshold)),
                (max(low, threshold + 1), high),
        ):
            if piece_low <= piece_high:
                pieces.append((piece_low, piece_high, count))
    return pieces


def move(runs, instruction):
    moved = []
    for low, high, count in runs:
        # Reflections swap the ends
        new_low, new_high = sorted((instruction(low), instruction(high)))
        moved.append((new_low, new_high, count))
    return moved


def merge(runs):
    boundaries = sorted({low for low, _, _ in runs} | {high + 1 for _, high, _ in runs})
    merged = []
    for gap_start, next_boundary in zip(boundaries, boundaries[1:]):
        count = sum(run_count for low, high, run_count in runs if low <= gap_start <= high)
        if count:
            merged.append((gap_start, next_boundary - 1, count))
    return merged


def count_starts(program, thresholds, target):
    runs = [(-inf, inf, 1)]
    for instruction, threshold in zip(program, thresholds):
        if threshold is not None:
            runs = split_at(runs, threshold)
        runs = merge(move(runs, instruction))
    return sum(count for low, high, count in runs if low <= target <= high)


PROGRAM, THRESHOLDS = load_input("input.txt")
print(f"Part One: {run(PROGRAM, 2026)}")
print(f"Part Two: {count_starts(PROGRAM, THRESHOLDS, 2026)}")
