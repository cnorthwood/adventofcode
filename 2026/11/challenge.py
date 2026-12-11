#!/usr/bin/env python3

from functools import partial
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
    with open(filename) as f:
        for line in f:
            for instruction_re, operator in INSTRUCTIONS.items():
                if match := instruction_re.fullmatch(line.strip()):
                    x = int(match.group("x"))
                    if "y" in match.groupdict():
                        y = int(match.group("y"))
                        program.append(partial(operator, x, y))
                    else:
                        program.append(partial(operator, x))
                    break
            else:
                raise ValueError(f"Invalid instruction: {line.strip()}")
    return program


def run(program, acc):
    for instruction in program:
        acc = instruction(acc)
    return acc


PROGRAM = load_input("input.txt")
print(f"Part One: {run(PROGRAM, 2026)}")
