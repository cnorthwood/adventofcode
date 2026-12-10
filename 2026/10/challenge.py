#!/usr/bin/env python3

from collections import deque
from heapq import heappop, heappush
from itertools import count
from math import prod


def load_input(filename):
    starts = set()
    shelters = set()
    paths = set()

    with open(filename, "r") as f:
        for y, line in enumerate(f):
            if not line.strip():
                yield starts, shelters, paths
                starts = set()
                shelters = set()
                paths = set()
            for x, c in enumerate(line):
                if c == "@":
                    starts.add((x, y))
                    paths.add((x, y))
                elif c == "S":
                    shelters.add((x, y))
                    paths.add((x, y))
                elif c == ".":
                    paths.add((x, y))

    yield starts, shelters, paths


def neighbours(pos):
    x, y = pos
    yield x - 1, y
    yield x + 1, y
    yield x, y - 1
    yield x, y + 1


def shortest_path(start, shelters, paths):
    q = deque([[start]])

    while seen_so_far := q.popleft():
        if seen_so_far[-1] in shelters:
            return len(seen_so_far) - 1

        for neighbour in neighbours(seen_so_far[-1]):
            if neighbour in paths and neighbour not in seen_so_far:
                q.append(seen_so_far + [neighbour])


def moves(starts, paths):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        next_location = frozenset((x + dx, y + dy) if (x + dx, y + dy) in paths else (x, y) for x, y in starts)
        if next_location != starts:
            yield next_location


def distances_to_shelter(shelters, walkable):
    distance_to = {shelter: 0 for shelter in shelters}
    queue = deque(shelters)
    while queue:
        position = queue.popleft()
        for neighbour in neighbours(position):
            if neighbour in walkable and neighbour not in distance_to:
                distance_to[neighbour] = distance_to[position] + 1
                queue.append(neighbour)
    return distance_to


def shortest_multipath(starts, shelters, paths):
    # Start tiles are floor too, so robots must be able to step back onto them
    walkable = paths | starts
    distance_to = distances_to_shelter(shelters, walkable)

    def heuristic(robots):
        return max(distance_to[robot] for robot in robots)

    start_state = frozenset(starts)
    best_steps_to = {start_state: 0}
    tie_breaker = count()
    queue = [(heuristic(start_state), next(tie_breaker), 0, start_state)]

    while queue:
        _, _, steps, robots = heappop(queue)
        if steps > best_steps_to[robots]:
            continue
        if robots <= shelters:
            return steps

        for next_robots in moves(robots, walkable):
            next_steps = steps + 1
            if next_steps < best_steps_to.get(next_robots, next_steps + 1):
                best_steps_to[next_robots] = next_steps
                heappush(queue, (next_steps + heuristic(next_robots), next(tie_breaker), next_steps, next_robots))


REGIONS = list(load_input("input.txt"))

print(f"Part One: {prod(sum(shortest_path(start, shelters, paths) for start in starts) for starts, shelters, paths in REGIONS)}")
print(f"Part Two: {prod(shortest_multipath(starts, shelters, paths) for starts, shelters, paths in REGIONS)}")
