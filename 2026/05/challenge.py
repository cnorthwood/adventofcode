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


def all_seen_numbers(buttons: List[Callable], max_presses: int = 3):
    seen_buttons = set()
    for num_presses in range(max_presses + 1):
        for button_sequence in product(buttons, repeat=num_presses):
            result = apply_buttons(button_sequence)
            seen_buttons.add(result)
    return seen_buttons


def valid_sequences(buttons: List[Callable]):
    numbers_found = set()
    still_valid = [(button, ) for button in buttons]
    while still_valid:
        to_be_tested = still_valid[:]
        still_valid = []
        for base_sequence in to_be_tested:
            for button in buttons:
                sequence = base_sequence + (button,)
                result = apply_buttons(sequence)
                if len(str(result)) <= 4 and result not in numbers_found:
                    still_valid.append(sequence)
                    numbers_found.add(result)
    return sum(numbers_found)

# assert(apply_buttons([]) == 0)
# assert(apply_buttons(load_input("[9] [oct] [bksp]")) == 1)
# print(apply_buttons(load_input("[9] [*9] [9]")))


with open("input.txt", "r") as f:
    BUTTONS = load_input(f.read().strip())

print(f"Part One: {sum(all_seen_numbers(BUTTONS))}")
print(f"Part Two: {valid_sequences(BUTTONS)}")
