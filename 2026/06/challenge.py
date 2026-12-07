#!/usr/bin/env python3

from collections import defaultdict, deque


def load_input(filename):
    graph = defaultdict(set)
    with open(filename, "r") as f:
        for line in f:
            a, bs = line.strip().split("-")
            for b in bs.split(","):
                graph[a].add(b)
                graph[b].add(a)
    return graph


def distances_to_edge(graph):
    distances = {}
    this_layer = {light_id for light_id, neighbours in graph.items() if len(neighbours) < 4}
    distances.update({light_id: 0 for light_id in this_layer})
    layer = 1
    left_to_check = set(graph.keys()) - this_layer
    while left_to_check:
        this_layer = {neighbour_id for light_id in this_layer for neighbour_id in graph[light_id] if not neighbour_id in distances}
        distances.update({light_id: layer for light_id in this_layer})
        layer += 1
        left_to_check -= this_layer
    return distances


def layout_graph(graph):
    coords = {}
    q = deque()
    start = next(light_id for light_id, neighbours in graph.items() if len(neighbours) == 2) # find first corner
    neighbours = list(graph[start])
    coords[start] = (0, 0)
    coords[neighbours[0]] = (0, 1)
    q.append(neighbours[0])
    coords[neighbours[1]] = (1, 0)
    q.append(neighbours[1])
    while q:
        light_id = q.popleft()
        for neighbour_id in graph[light_id]:
            if neighbour_id in coords:
                continue
            position = find_square_position(graph, coords, light_id, neighbour_id)
            if position is None:
                position = find_straight_position(graph, coords, light_id, neighbour_id)
            if position is None:
                continue
            coords[neighbour_id] = position
            q.append(neighbour_id)
    return coords


def find_square_position(graph, coords, light_id, neighbour_id):
    light_x, light_y = coords[light_id]
    for placed_neighbour_id in graph[light_id]:
        if placed_neighbour_id not in coords:
            continue
        for diagonal_id in graph[placed_neighbour_id]:
            if diagonal_id not in coords or diagonal_id == light_id:
                continue
            if neighbour_id in graph[diagonal_id]:
                placed_x, placed_y = coords[placed_neighbour_id]
                diagonal_x, diagonal_y = coords[diagonal_id]
                step_x = diagonal_x - placed_x
                step_y = diagonal_y - placed_y
                return (light_x + step_x, light_y + step_y)
    return None


def find_straight_position(graph, coords, light_id, neighbour_id):
    light_x, light_y = coords[light_id]
    for placed_neighbour_id in graph[light_id]:
        if placed_neighbour_id not in coords:
            continue
        # A shared neighbour means placed_neighbour is at a right angle to us, not directly behind
        shared = (set(graph[neighbour_id]) & set(graph[placed_neighbour_id])) - {light_id}
        if shared:
            continue
        placed_x, placed_y = coords[placed_neighbour_id]
        step_x = light_x - placed_x
        step_y = light_y - placed_y
        return (light_x + step_x, light_y + step_y)
    return None


def translate(coords):
    light_1_x, light_1_y = coords["1"]
    dx = FIXED_LIGHTS["1"][0] - light_1_x
    dy = FIXED_LIGHTS["1"][1] - light_1_y
    return {light_id: (pos[0] + dx, pos[1] + dy) for light_id, pos in coords.items()}


def is_aligned(coords):
    return all(coords[light_id] == expected_pos for light_id, expected_pos in FIXED_LIGHTS.items())


def grid_rotation(coords):
    yield coords
    yield {light_id: (-pos[1], pos[0]) for light_id, pos in coords.items()}
    yield {light_id: (-pos[0], -pos[1]) for light_id, pos in coords.items()}
    yield {light_id: (pos[1], -pos[0]) for light_id, pos in coords.items()}
    flipped = {light_id: (-pos[0], pos[1]) for light_id, pos in coords.items()}
    yield flipped
    yield {light_id: (-pos[1], pos[0]) for light_id, pos in flipped.items()}
    yield {light_id: (-pos[0], -pos[1]) for light_id, pos in flipped.items()}
    yield {light_id: (pos[1], -pos[0]) for light_id, pos in flipped.items()}


def align_grid(coords):
    for rotated_coords in grid_rotation(coords):
        translated_coords = translate(rotated_coords)
        if is_aligned(translated_coords):
            return translated_coords


GRAPH = load_input("input.txt")
DISTANCES = distances_to_edge(GRAPH)
print(f"Part One: {max(DISTANCES.keys(), key=lambda k: DISTANCES[k])}")

COORDS = layout_graph(GRAPH)
FIXED_LIGHTS = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
ALIGNED_GRID = align_grid(COORDS)
print(f"Part Two: {ALIGNED_GRID['2026'][0]},{ALIGNED_GRID['2026'][1]}")
