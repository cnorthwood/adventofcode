#!/usr/bin/env python3

from collections import defaultdict, deque
import re

import z3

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


def solve_location(instructions, target_id):
    # Only model locations linked to the target, so a contradiction in the
    # unrelated "non-shovel" instructions can't make the whole system unsolvable.
    neighbours = defaultdict(set)
    for location_id, definitions in instructions.items():
        for instruction in definitions:
            match instruction:
                case ("relative", anchor_id, _, _):
                    input_ids = [anchor_id]
                case ("between", first_id, second_id):
                    input_ids = [first_id, second_id]
                case _:
                    input_ids = []
            for input_id in input_ids:
                neighbours[location_id].add(input_id)
                neighbours[input_id].add(location_id)

    component = {target_id}
    to_visit = deque([target_id])
    while to_visit:
        for neighbour_id in neighbours[to_visit.popleft()]:
            if neighbour_id not in component:
                component.add(neighbour_id)
                to_visit.append(neighbour_id)

    solver = z3.Solver()
    # Reals, not Ints: some midpoints land on half-coordinates, which an integer model rejects as a contradiction.
    coordinates = {
        location_id: (z3.Real(f"{location_id}_x"), z3.Real(f"{location_id}_y"))
        for location_id in component
    }

    for location_id in component:
        location_x, location_y = coordinates[location_id]
        for instruction in instructions.get(location_id, ()):
            # Labelled so an unsolvable system can report which instructions clash.
            label = z3.Bool(f"{location_id} {instruction}")
            match instruction:
                case ("absolute", x, y):
                    solver.assert_and_track(z3.And(location_x == x, location_y == y), label)
                case ("relative", anchor_id, dx, dy):
                    anchor_x, anchor_y = coordinates[anchor_id]
                    solver.assert_and_track(z3.And(location_x == anchor_x + dx, location_y == anchor_y + dy), label)
                case ("between", first_id, second_id):
                    first_x, first_y = coordinates[first_id]
                    second_x, second_y = coordinates[second_id]
                    solver.assert_and_track(z3.And(2 * location_x == first_x + second_x, 2 * location_y == first_y + second_y), label)

    if solver.check() != z3.sat:
        clashing = "\n".join(sorted(str(label) for label in solver.unsat_core()))
        raise ValueError(f"the instructions around {target_id} contradict each other:\n{clashing}")

    target_x, target_y = coordinates[target_id]
    model = solver.model()
    answer = (
        model.eval(target_x, model_completion=True).as_fraction(),
        model.eval(target_y, model_completion=True).as_fraction(),
    )

    # z3 returns *a* solution, so check no other position for the target also fits.
    solver.add(z3.Or(target_x != answer[0], target_y != answer[1]))
    if solver.check() != z3.unsat:
        raise ValueError(f"{target_id} isn't uniquely determined by the instructions")

    return tuple(int(value) if value.denominator == 1 else value for value in answer)


PART_TWO = solve_location(INSTRUCTIONS, "X")
print(f"Part Two: {PART_TWO[0]},{PART_TWO[1]}")
