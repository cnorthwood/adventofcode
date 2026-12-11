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


CONNECTS_TOWARDS = {
    (0, -1): CONNECTS_UP,
    (0, 1): CONNECTS_DOWN,
    (-1, 0): CONNECTS_LEFT,
    (1, 0): CONNECTS_RIGHT,
}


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


def connections(coord, tile):
    x, y = coord
    return [(x + dx, y + dy) for dx, dy in NEIGHBOUR_OFFSETS[tile]]


def follow(options, start, towards):
    path = [start]
    previous, current = start, towards
    while current != start and len(options.get(current, frozenset())) == 1:
        path.append(current)
        first, second = connections(current, next(iter(options[current])))
        previous, current = current, second if first == previous else first
    return path, current


def forbid_premature_closures(options):
    trace_count = sum(1 for possible in options.values() if possible)
    narrowed = dict(options)
    checked = set()

    for start, possible in options.items():
        if len(possible) != 1 or start in checked:
            continue

        one_way, other_way = connections(start, next(iter(possible)))
        path_one, open_one = follow(options, start, one_way)
        if open_one == start:
            checked.update(path_one)
            continue
        path_other, open_other = follow(options, start, other_way)
        segment = set(path_one) | set(path_other)
        checked |= segment

        if len(options.get(open_one, frozenset())) < 2 or len(options.get(open_other, frozenset())) < 2:
            continue

        offset = (open_other[0] - open_one[0], open_other[1] - open_one[1])
        if offset not in CONNECTS_TOWARDS or len(segment) + 2 == trace_count:
            continue

        reverse = (-offset[0], -offset[1])
        narrowed[open_one] = narrowed[open_one] - CONNECTS_TOWARDS[offset]
        narrowed[open_other] = narrowed[open_other] - CONNECTS_TOWARDS[reverse]
        if not narrowed[open_one] or not narrowed[open_other]:
            return None

    return narrowed


def settle(options):
    while True:
        options = propagate(options)
        if options is None or has_loop(options):
            return None
        narrowed = forbid_premature_closures(options)
        if narrowed is None:
            return None
        if narrowed == options:
            return options
        options = narrowed


def search(options):
    options = settle(options)
    if options is None:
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


OPTIONS = to_options(load_input("input.txt"))

print(f"Part One: {print_time(to_grid(propagate(OPTIONS)))}")
print(f"Part Two: {print_time(to_grid(search(OPTIONS)))}")
