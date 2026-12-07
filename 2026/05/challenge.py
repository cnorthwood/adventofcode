#!/usr/bin/env python3

from pprint import pprint
from itertools import product
import re
from typing import Callable, List


def append_factory(value: str):
    def append(a: int):
        if a == 0:
            return int(value)
        return int(str(a) + value)
    return append


def mult_factory(value: str):
    def mult(a: int):
        return int(value) * a
    return mult


def div_factory(value: str):
    def div(a: int):
        return a // int(value)
    return div


def replace_factory(a: str, b: str):
    def replace(total: int):
        return int(str(total).replace(a, b))
    return replace


def oct_factory():
    def oct_(a: int):
        return int(f"{a:o}")
    return oct_


def backspace_factory():
    def backspace(a: int):
        if a < 10:
            return 0
        return int(str(a)[:-1])
    return backspace


BUTTON_EFFECTS = {
    re.compile(r'\[(?P<value>\d+)]'): append_factory,
    re.compile(r'\[\*(?P<value>\d+)]'): mult_factory,
    re.compile(r'\[/(?P<value>\d+)]'): div_factory,
    re.compile(r'\[(?P<a>\d+)->(?P<b>\d+)]'): replace_factory,
    re.compile(r'\[oct]'): oct_factory,
    re.compile(r'\[bksp]'): backspace_factory,
}

def load_input(button_texts: str):
    button_texts = button_texts.split()
    buttons = []

    for button_text in button_texts:
        for expr, factory in BUTTON_EFFECTS.items():
            if match := expr.search(button_text):
                buttons.append(factory(**match.groupdict()))
                break

    return buttons


def apply_buttons(buttons: List[Callable]):
    a = 0
    for button in buttons:
        a = button(a)
    return a


def build_button_map(buttons: List[Callable], max_presses: int = 3):
    button_map = {}
    for num_presses in range(max_presses + 1):
        for button_sequence in product(buttons, repeat=num_presses):
            result = apply_buttons(button_sequence)
            if result not in button_map:
                button_map[result] = button_sequence
    return button_map

# assert(apply_buttons([]) == 0)
# assert(apply_buttons(load_input("[9] [oct] [bksp]")) == 1)
# print(apply_buttons(load_input("[9] [*9] [9]")))


# BUTTON_MAP = build_button_map(load_input("[9] [*9] [/2] [1->9] [oct] [bksp]"))
with open("input.txt", "r") as f:
    BUTTON_MAP = build_button_map(load_input(f.read().strip()))

print(f"Part One: {sum(BUTTON_MAP.keys())}")
