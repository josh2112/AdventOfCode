"""https://adventofcode.com/2026/day/5"""

import itertools
import re
from collections.abc import Callable

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


# 2154 is too low? but code works for example!
def prob_1(data: list[str]) -> int:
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

    results = {0}

    for i in range(len(buttons)):
        results.add(buttons[i](0))

    for i, j in itertools.product(range(len(buttons)), repeat=2):
        results.add(buttons[j](buttons[i](0)))

    for i, j, k in itertools.product(range(len(buttons)), repeat=3):
        results.add(buttons[k](buttons[j](buttons[i](0))))

    return sum(results)


def prob_2(data: list[str]) -> int:
    # Part 2:
    # - Doesn't make sense to start with any button other than a digit or [0->x]
    # - Any number of button presses -- how do we know when to limit it?
    # - functools.cache?
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
