#!/usr/bin/env python3


OBSTRUCTION = "#"
DAMAGED = "."
VERTICAL = "|"
HORIZONTAL = "-"
BELOW_RIGHT = "F"
BELOW_LEFT = "7"
ABOVE_RIGHT = "L"
ABOVE_LEFT = "J"


PRINT_TIMES = {
    VERTICAL: 2,
    HORIZONTAL: 3,
    BELOW_RIGHT: 5,
    BELOW_LEFT: 7,
    ABOVE_RIGHT: 11,
    ABOVE_LEFT: 13,
}


CONNECTS_UP = frozenset({VERTICAL, ABOVE_LEFT, ABOVE_RIGHT})
CONNECTS_DOWN = frozenset({VERTICAL, BELOW_LEFT, BELOW_RIGHT})
CONNECTS_LEFT = frozenset({HORIZONTAL, ABOVE_LEFT, BELOW_LEFT})
CONNECTS_RIGHT = frozenset({HORIZONTAL, ABOVE_RIGHT, BELOW_RIGHT})


def load_input(filename):
    with open(filename) as f:
        return {(x, y): c for y, line in enumerate(f.readlines()) for x, c in enumerate(line.strip())}


def only_option(coord, grid):
    x, y = coord

    possibilities = set(PRINT_TIMES.keys())

    above = grid.get((x, y - 1), OBSTRUCTION)
    below = grid.get((x, y + 1), OBSTRUCTION)
    left = grid.get((x - 1, y), OBSTRUCTION)
    right = grid.get((x + 1, y), OBSTRUCTION)

    if above != DAMAGED and above not in CONNECTS_DOWN:
        possibilities -= CONNECTS_UP

    if below != DAMAGED and below not in CONNECTS_UP:
        possibilities -= CONNECTS_DOWN

    if left != DAMAGED and left not in CONNECTS_RIGHT:
        possibilities -= CONNECTS_LEFT

    if right != DAMAGED and right not in CONNECTS_LEFT:
        possibilities -= CONNECTS_RIGHT

    if above in CONNECTS_DOWN:
        possibilities &= CONNECTS_UP

    if below in CONNECTS_UP:
        possibilities &= CONNECTS_DOWN

    if left in CONNECTS_RIGHT:
        possibilities &= CONNECTS_LEFT

    if right in CONNECTS_LEFT:
        possibilities &= CONNECTS_RIGHT

    if len(possibilities) == 1:
        return possibilities.pop()

    return None


def print_time(grid):
    return sum(PRINT_TIMES[char] * (1 + y + 1000 * x) for (x, y), char in grid.items() if char in PRINT_TIMES)


def print_grid(grid):
    WIDTH = max(x for x, y in grid.keys()) + 1
    HEIGHT = max(y for x, y in grid.keys()) + 1
    for y in range(HEIGHT):
        print(''.join(c for x in range(WIDTH) for c in grid[x, y]))


assert(print_time({(2, 25): "J"}) == 26338)


def main(grid):
    stable = False
    while not stable:
        stable = True
        for coord, char in grid.items():
            if char != DAMAGED:
                continue
            resolved_trace = only_option(coord, grid)
            if resolved_trace is not None:
                stable = False
                grid[coord] = resolved_trace
    return grid


INPUT = load_input("input.txt")
print_grid(INPUT)
print()
main(INPUT)
print_grid(INPUT)
print(f"Part One: {print_time(INPUT)}")
