#!/usr/bin/env python3

from itertools import count

def load_input(filename):
    with open(filename) as f:
        for line in f:
            if line.startswith("Seed: "):
                seed = line.split(":")[1].strip()
            if line.startswith("Password start: "):
                start = int(line.split(":")[1].strip())
            if line.startswith("Password length: "):
                length = int(line.split(":")[1].strip())
    return {"seed": seed, "start": start, "length": length}


def main(seed: str, start: int, length: int) -> str:
    password = seed
    for step in count():
        if len(password) > start + length:
            break
        password = password + password[step:step + step + 1][::-1]

    return password[start - 1:start+length-1]


# assert(main(seed="abcde", start=60, length=8) == "dceacbed")

INPUT = load_input("input.txt")
print(f"Part One: {main(**INPUT)}")
