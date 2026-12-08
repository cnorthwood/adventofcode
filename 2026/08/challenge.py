#!/usr/bin/env python3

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


def char_at_position(seed: str, i: int) -> str:
    while i >= len(seed):
        step = 0
        chunk_start = len(seed)
        while chunk_start + (step + 1) <= i:
            chunk_start += step + 1
            step += 1
        offset = i - chunk_start
        i = step + step - offset
    return seed[i]


def main(seed: str, start: int, length: int) -> str:
    return ''.join(char_at_position(seed, start - 1 + i) for i in range(length))


assert(main(seed="abcde", start=60, length=8) == "dceacbed")

INPUT = load_input("input.txt")
print(f"Part One: {main(**INPUT)}")
print(f"Part One: {main(seed=INPUT['seed'], start=INPUT['start'] + 100000000000000, length=INPUT['length'])}")
