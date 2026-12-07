#!/usr/bin/env python3

from collections import defaultdict
from functools import cache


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


GRAPH = load_input("input.txt")
DISTANCES = distances_to_edge(GRAPH)
print(f"Part One: {max(DISTANCES.keys(), key=lambda k: DISTANCES[k])}")
