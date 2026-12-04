"""https://adventofcode.com/2026/day/4"""

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def prob_1(data: list[str]):
    # Strategy: looking at increasing sequence lengths (ln), take a char from the same index of each sequence and ensure
    # at most one non-wildcard (e.g. 3 can't work for 'o??v?y' because of o,v; but 4 works because o,? and ?,y)
    return sum(
        next(
            ln for ln in range(1, len(line) + 1) if all(len(set(line[j::ln].replace("?", ""))) <= 1 for j in range(ln))
        )
        for line in data
    )


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, lambda data: prob_1(["".join(data)]))
