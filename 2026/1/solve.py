"""https://adventofcode.com/2026/day/1"""

from collections import Counter
from functools import reduce
from operator import mul

from aoclib.runner import solve

# Input file path (or pass with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or pass with -p <1|2|all>)
PART = 1


def calc(data: list[str], p2: bool = False) -> int:
    tallies = Counter(data)
    return reduce(mul, (int(k) for k, v in tallies.items() if v in sorted(tallies.values(), reverse=p2)[-3:]))


if __name__ == "__main__":
    solve(__file__, PART, INPUT, lambda d: calc(d), lambda d: calc(d, True))
