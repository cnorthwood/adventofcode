#!/usr/bin/env python3

from collections import defaultdict, deque
import re

LINE_RE = re.compile(r'(?P<location_id>\w+) is (at (?P<abs_x>\d+),(?P<abs_y>\d+)|(?P<dx>[+-]\d+),(?P<dy>[+-]\d+) from (?P<d_anchor>\w+)|between (?P<between_a>\w+) and (?P<between_b>\w+))')

def load_input(filename):
    instructions = defaultdict(set)
    with open(filename) as f:
        for line in f:
            match = LINE_RE.match(line)
            if match.group("abs_x") is not None:
                instructions[match.group("location_id")].add(("absolute", int(match.group("abs_x")), int(match.group("abs_y"))))
            elif match.group("dx") is not None:
                instructions[match.group("location_id")].add(("relative", match.group("d_anchor"), int(match.group("dx")), int(match.group("dy"))))
            elif match.group("between_a") is not None:
                instructions[match.group("location_id")].add(("between", match.group("between_a"), match.group("between_b")))
            else:
                raise ValueError(f"unparseable line: {line}")
    return instructions


INSTRUCTIONS = load_input("input.txt")
RESOLVED_LOCATIONS = {}


def enhance_instructions():
    base_instructions = INSTRUCTIONS.copy()
    for location, instructions in base_instructions.items():
        for instruction in instructions.copy():
            if instruction[0] == "relative":
                INSTRUCTIONS[instruction[1]].add(("relative", location, -instruction[2], -instruction[3]))
            elif instruction[0] == "between":
                INSTRUCTIONS[instruction[1]].add(("double_neg", location, instruction[2])) # twice as far in a negative direction
                INSTRUCTIONS[instruction[2]].add(("double_pos", instruction[1], location)) # twice as far in a positive direction
            for potential_identity, potential_duplicates in base_instructions.items():
                if location == potential_identity:
                    continue
                for potential_duplicate in potential_duplicates:
                    if instruction == potential_duplicate:
                        INSTRUCTIONS[location].add(("identity", potential_identity))


def populate_knowns():
    sweep_complete = False
    while not sweep_complete:
        sweep_complete = True
        for location_id, instructions in INSTRUCTIONS.items():
            if location_id in RESOLVED_LOCATIONS:
                continue
            for instruction in instructions:
                if instruction[0] == "absolute":
                    RESOLVED_LOCATIONS[location_id] = (instruction[1], instruction[2])
                    sweep_complete = False
                    break
                elif instruction[0] == "relative":
                    if instruction[1] in RESOLVED_LOCATIONS:
                        anchor_location = RESOLVED_LOCATIONS[instruction[1]]
                        RESOLVED_LOCATIONS[location_id] = (anchor_location[0] + instruction[2], anchor_location[1] + instruction[3])
                        sweep_complete = False
                        break
                elif instruction[0] == "between":
                    if instruction[1] in RESOLVED_LOCATIONS and instruction[2] in RESOLVED_LOCATIONS:
                        location_a = RESOLVED_LOCATIONS[instruction[1]]
                        location_b = RESOLVED_LOCATIONS[instruction[2]]
                        RESOLVED_LOCATIONS[location_id] = (location_a[0] + location_b[0]) // 2, (location_a[1] + location_b[1]) // 2
                        sweep_complete = False
                        break
                elif instruction[0] == "double_pos":
                    if instruction[1] in RESOLVED_LOCATIONS and instruction[2] in RESOLVED_LOCATIONS:
                        location_a = RESOLVED_LOCATIONS[instruction[1]]
                        location_b = RESOLVED_LOCATIONS[instruction[2]]
                        dx = location_b[0] - location_a[0]
                        dy = location_b[1] - location_a[1]
                        RESOLVED_LOCATIONS[location_id] = location_b[0] + dx, location_b[1] + dy
                        sweep_complete = False
                        break
                elif instruction[0] == "double_neg":
                    if instruction[1] in RESOLVED_LOCATIONS and instruction[2] in RESOLVED_LOCATIONS:
                        location_a = RESOLVED_LOCATIONS[instruction[1]]
                        location_b = RESOLVED_LOCATIONS[instruction[2]]
                        dx = location_b[0] - location_a[0]
                        dy = location_b[1] - location_a[1]
                        RESOLVED_LOCATIONS[location_id] = location_a[0] - dx, location_a[1] - dy
                        sweep_complete = False
                        break
                elif instruction[0] == "identity":
                    if instruction[1] in RESOLVED_LOCATIONS:
                        RESOLVED_LOCATIONS[location_id] = RESOLVED_LOCATIONS[instruction[1]]
                        sweep_complete = False
                        break


enhance_instructions()
populate_knowns()


PART_ONE = RESOLVED_LOCATIONS["SHOVEL"]
print(f"Part One: {PART_ONE[0]},{PART_ONE[1]}")

PART_TWO = RESOLVED_LOCATIONS["X"]
print(f"Part Two: {PART_TWO[0]},{PART_TWO[1]}")
