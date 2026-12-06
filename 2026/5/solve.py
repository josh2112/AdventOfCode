"""https://adventofcode.com/2026/day/5"""

import re
from collections.abc import Callable

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def parse(data: list[str]) -> list[Callable[[int], int]]:
    buttons: list[Callable[[int], int]] = []
    for v in [m.group(1) for m in re.finditer(r"\[([^\]]+)\]", data[0])]:
        if v[0] == "*":
            m = int(v[1:])
            buttons.append(lambda x, m=m: x * m)
        elif v[0] == "/":
            d = int(v[1:])
            buttons.append(lambda x, d=d: x // d)
        elif v[0] == "o":
            buttons.append(lambda x: int(oct(x)[2:]))
        elif v[0] == "b":
            buttons.append(lambda x: int(str(x)[:-1]) if x > 9 else 0)
        elif "-" in v:
            a, b = v.split("->")
            buttons.append(lambda x, a=a, b=b: int(str(x).replace(a, b)))
        else:
            c = int(v)
            buttons.append(lambda x, c=c: x * 10 + c)

    return buttons


def prob_1(data: list[str]) -> int:
    buttons = parse(data)
    results = {0}
    frontier = set(results)

    for _ in range(3):
        frontier = {b(r) for r in frontier for b in buttons} - results
        results |= frontier

    return sum(results)


def prob_2(data: list[str]) -> int:
    buttons = parse(data)
    results = {0}
    frontier = set(results)

    while frontier := {v for r in frontier for b in buttons if (v := b(r)) < 10_000} - results:
        results |= frontier

    return sum(results)


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
