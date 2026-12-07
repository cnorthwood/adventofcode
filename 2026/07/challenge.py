#!/usr/bin/env python3

import re

LINE_RE = re.compile(r'(?P<location_id>\w+) is (at (?P<abs_x>\d+),(?P<abs_y>\d+)|(?P<dx>[+-]\d+),(?P<dy>[+-]\d+) from (?P<d_anchor>\w+)|between (?P<between_a>\w+) and (?P<between_b>\w+))')

def load_input(filename):
    instructions = {}
    with open(filename) as f:
        for line in f:
            match = LINE_RE.match(line)
            if match.group("abs_x") is not None:
                instructions[match.group("location_id")] = ("absolute", int(match.group("abs_x")), int(match.group("abs_y")))
            elif match.group("dx") is not None:
                instructions[match.group("location_id")] = ("relative", match.group("d_anchor"), int(match.group("dx")), int(match.group("dy")))
            elif match.group("between_a") is not None:
                instructions[match.group("location_id")] = ("between", match.group("between_a"), match.group("between_b"))
            else:
                raise ValueError(f"unparseable line: {line}")
    return instructions


INSTRUCTIONS = load_input("input.txt")
RESOLVED_LOCATIONS = {}

def resolve_location(location_id):
    if location_id not in RESOLVED_LOCATIONS:
        if INSTRUCTIONS[location_id][0] == "absolute":
            RESOLVED_LOCATIONS[location_id] = (INSTRUCTIONS[location_id][1], INSTRUCTIONS[location_id][2])
        elif INSTRUCTIONS[location_id][0] == "relative":
            anchor_location = resolve_location(INSTRUCTIONS[location_id][1])
            RESOLVED_LOCATIONS[location_id] = (anchor_location[0] + INSTRUCTIONS[location_id][2], anchor_location[1] + INSTRUCTIONS[location_id][3])
        elif INSTRUCTIONS[location_id][0] == "between":
            location_a = resolve_location(INSTRUCTIONS[location_id][1])
            location_b = resolve_location(INSTRUCTIONS[location_id][2])
            RESOLVED_LOCATIONS[location_id] = (location_a[0] + location_b[0]) // 2, (location_a[1] + location_b[1]) // 2

    return RESOLVED_LOCATIONS[location_id]

PART_ONE = resolve_location("SHOVEL")
print(f"Part One: {PART_ONE[0]},{PART_ONE[1]}")
