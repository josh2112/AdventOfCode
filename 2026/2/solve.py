"""https://adventofcode.com/2026/day/2"""

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def prob_1(data: list[str]) -> int:
    PATTERN = "roygbv"
    LEN = len(PATTERN)

    dist = 0

    for w in data[0]:
        delta = PATTERN.index(w) - (dist % LEN)
        dist += delta + (LEN if delta <= 0 else 0)

    return dist


def prob_2(data: list[str]) -> int:
    return prob_1([sorted(data[0], key=lambda c: "rvbgyo".index(c))])


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
