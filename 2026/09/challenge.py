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


NEIGHBOUR_OFFSETS = {
    VERTICAL: ((0, -1), (0, 1)),
    HORIZONTAL: ((-1, 0), (1, 0)),
    BELOW_RIGHT: ((0, 1), (1, 0)),
    BELOW_LEFT: ((0, 1), (-1, 0)),
    ABOVE_RIGHT: ((0, -1), (1, 0)),
    ABOVE_LEFT: ((0, -1), (-1, 0)),
}


def load_input(filename):
    with open(filename) as f:
        return {(x, y): c for y, line in enumerate(f.readlines()) for x, c in enumerate(line.strip())}


def narrow_options(coord, options):
    x, y = coord

    possibilities = set(options[coord])

    above = options.get((x, y - 1), frozenset())
    below = options.get((x, y + 1), frozenset())
    left = options.get((x - 1, y), frozenset())
    right = options.get((x + 1, y), frozenset())

    if not (above & CONNECTS_DOWN):
        possibilities -= CONNECTS_UP

    if not (below & CONNECTS_UP):
        possibilities -= CONNECTS_DOWN

    if not (left & CONNECTS_RIGHT):
        possibilities -= CONNECTS_LEFT

    if not (right & CONNECTS_LEFT):
        possibilities -= CONNECTS_RIGHT

    # An obstruction is the empty set, which is trivially a subset of anything
    if above and above <= CONNECTS_DOWN:
        possibilities &= CONNECTS_UP

    if below and below <= CONNECTS_UP:
        possibilities &= CONNECTS_DOWN

    if left and left <= CONNECTS_RIGHT:
        possibilities &= CONNECTS_LEFT

    if right and right <= CONNECTS_LEFT:
        possibilities &= CONNECTS_RIGHT

    return frozenset(possibilities)


def print_time(grid):
    return sum(PRINT_TIMES[char] * (1 + y + 1000 * x) for (x, y), char in grid.items() if char in PRINT_TIMES)


def to_options(grid):
    return {
        coord: frozenset() if char == OBSTRUCTION
        else frozenset(PRINT_TIMES) if char == DAMAGED
        else frozenset({char})
        for coord, char in grid.items()
    }


def to_grid(options):
    return {
        coord: next(iter(possible)) if len(possible) == 1
        else OBSTRUCTION if not possible
        else DAMAGED
        for coord, possible in options.items()
    }


def propagate(options):
    options = dict(options)
    changed = True
    while changed:
        changed = False
        for coord, current in options.items():
            if not current:
                continue
            narrowed = narrow_options(coord, options)
            if not narrowed:
                return None
            if narrowed != current:
                changed = True
                options[coord] = narrowed
    return options


def has_loop(options):
    trace_count = sum(1 for possible in options.values() if possible)
    checked = set()

    for start, possible in options.items():
        if len(possible) != 1 or start in checked:
            continue

        previous, current = None, start
        loop_length = 0
        while True:
            checked.add(current)
            loop_length += 1

            tile = next(iter(options[current]))
            x, y = current
            neighbours = [(x + dx, y + dy) for dx, dy in NEIGHBOUR_OFFSETS[tile]]
            following = neighbours[1] if neighbours[0] == previous else neighbours[0]

            if following == start:
                if loop_length < trace_count:
                    return True
                break

            if len(options.get(following, frozenset())) != 1 or following in checked:
                break

            previous, current = current, following

    return False


def search(options):
    options = propagate(options)
    if options is None or has_loop(options):
        return None

    unresolved = [coord for coord, possible in options.items() if len(possible) > 1]
    if not unresolved:
        return options

    guess_coord = min(unresolved, key=lambda coord: len(options[coord]))
    for guess in options[guess_coord]:
        result = search({**options, guess_coord: frozenset({guess})})
        if result is not None:
            return result

    return None


def part_two(options):
    return to_grid(search(options))


OPTIONS = to_options(load_input("test.txt"))

print(f"Part One: {print_time(to_grid(propagate(OPTIONS)))}")
print(f"Part Two: {print_time(part_two(OPTIONS))}")
