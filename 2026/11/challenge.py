#!/usr/bin/env python3

from functools import partial
import re


def add(x, acc):
    return acc + x


def inverse_add(x, result):
    return {result - x}


def add_if_lt(x, y, acc):
    if acc < y:
        return acc + x
    else:
        return acc


def inverse_add_if_lt(x, y, acc):
    candidates = set()
    if acc - x < y:
        candidates.add(acc - x)
    if not acc < y:
        candidates.add(acc)
    return candidates


def add_if_gt(x, y, acc):
    if acc > y:
        return acc + x
    else:
        return acc


def inverse_add_if_gt(x, y, result):
    candidates = set()
    if result - x > y:
        candidates.add(result - x)
    if not result > y:
        candidates.add(result)
    return candidates


def sub(x, acc):
    return x - acc


def inverse_sub(x, result):
    return {x - result}


def sub_if_lt(x, y, acc):
    if acc < y:
        return x - acc
    else:
        return acc


def inverse_sub_if_lt(x, y, result):
    candidates = set()
    if x - result < y:
        candidates.add(x - result)
    if not result < y:
        candidates.add(result)
    return candidates


def sub_if_gt(x, y, acc):
    if acc > y:
        return x - acc
    else:
        return acc


def inverse_sub_if_gt(x, y, result):
    candidates = set()
    if x - result > y:
        candidates.add(x - result)
    if not result > y:
        candidates.add(result)
    return candidates


INSTRUCTIONS = {
    re.compile(r'^acc = acc \+ (?P<x>-?\d+)$'): (add, inverse_add),
    re.compile(r'^acc = acc \+ (?P<x>-?\d+) if acc < (?P<y>-?\d+)$'): (add_if_lt, inverse_add_if_lt),
    re.compile(r'^acc = acc \+ (?P<x>-?\d+) if acc > (?P<y>-?\d+)$'): (add_if_gt, inverse_add_if_gt),
    re.compile(r'^acc = (?P<x>-?\d+) - acc$'): (sub, inverse_sub),
    re.compile(r'^acc = (?P<x>-?\d+) - acc if acc < (?P<y>-?\d+)$'): (sub_if_lt, inverse_sub_if_lt),
    re.compile(r'^acc = (?P<x>-?\d+) - acc if acc > (?P<y>-?\d+)$'): (sub_if_gt, inverse_sub_if_gt),
}


def load_input(filename):
    program = []
    inverse_program = []
    with open(filename) as f:
        for line in f:
            for instruction_re, operator in INSTRUCTIONS.items():
                forward_operator, reverse_operator = operator
                if match := instruction_re.fullmatch(line.strip()):
                    x = int(match.group("x"))
                    if "y" in match.groupdict():
                        y = int(match.group("y"))
                        program.append(partial(forward_operator, x, y))
                        inverse_program.append(partial(reverse_operator, x, y))
                    else:
                        program.append(partial(forward_operator, x))
                        inverse_program.append(partial(reverse_operator, x))
                    break
            else:
                raise ValueError(f"Invalid instruction: {line.strip()}")
    return program, inverse_program


def run(program, acc):
    for instruction in program:
        acc = instruction(acc)
    return acc


def run_inverse(program, result):
    possible_accs = {result}
    for instruction in reversed(program):
        next_accs = set()
        for possible_acc in possible_accs:
            next_accs |= instruction(possible_acc)
        possible_accs = next_accs
    return possible_accs


PROGRAM, INVERSE_PROGRAM = load_input("input.txt")
print(f"Part One: {run(PROGRAM, 2026)}")
# print(f"Part Two: {len(run_inverse(INVERSE_PROGRAM, 2026))}")
