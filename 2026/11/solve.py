"""https://adventofcode.com/2026/day/11"""

from collections.abc import Callable
from typing import Generator

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def make_prog(data: list[str]) -> Generator[Callable[[int], int]]:
    for line in data:
        parts = line.split()[2:]
        if len(parts) < 4:
            if parts[0] == "acc":
                v = int(parts[2]) * (-1 if parts[1] == "-" else 1)
                yield lambda acc, v=v: acc + v
            else:
                v = int(parts[0])
                yield lambda acc, v=v: v - acc
        else:
            if parts[0] == "acc":
                v = int(parts[2]) * (-1 if parts[1] == "-" else 1)
                v2 = int(parts[6])
                if parts[5] == "<":
                    yield lambda acc, v=v, v2=v2: acc + v if acc < v2 else acc
                else:
                    yield lambda acc, v=v, v2=v2: acc + v if acc > v2 else acc
            else:
                v = int(parts[0])
                v2 = int(parts[6])
                if parts[5] == "<":
                    yield lambda acc, v=v, v2=v2: v - acc if acc < v2 else acc
                else:
                    yield lambda acc, v=v, v2=v2: v - acc if acc > v2 else acc


def prob_1(data: list[str]) -> int:
    instrs = list(make_prog(data))
    acc = 2026
    for i in instrs:
        acc = i(acc)
    return acc


def prob_2(data: list[str]) -> int:
    instrs = list(make_prog(data))

    def run(seed: int, last_x: int):
        acc = seed
        for i in instrs[-last_x:]:
            acc = i(acc)
        return acc

    for last_x in range(1, 6):
        print([i for i in range(2000, 4000) if run(i, last_x) == 2026])
    return

    seed_u = 0
    while run(seed_u) > 2026:
        seed_u -= 100
    seed_l = seed_u
    while (r := run(seed_l)) >= 2026:
        seed_l -= 1_000_000
        print(seed_l, r)

    print("limits:", seed_l, seed_u)

    # with open("x.txt", "w") as f:
    #    for seed2 in range(seed - 1_000_000, seed + 11_000, 1_000):
    #        f.write(f"{seed2}, {run(seed2)}\n")


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
