"""https://adventofcode.com/2026/day/7"""

from typing import Literal

from aoclib.runner import solve
from more_itertools import first

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1

# (loc, "off", dependencies, delta) or (loc, "btwn", dependencies)
Constraint = tuple[str, Literal["off"], set[str], tuple[int, int]] | tuple[str, Literal["btwn"], set[str]]


def find(data: list[str], target: str) -> str:
    def parse_coord(word: str) -> tuple[int, int]:
        x, y = map(int, word.split("at ")[-1].split(","))
        return (x, y)

    locs: dict[str, tuple[float, float]] = {}
    constraints: list[Constraint] = []

    for words in (line.split() for line in data):
        if "at" in words:
            locs[words[0]] = parse_coord(words[3])
        elif "from" in words:
            constraints.append((words[0], "off", {words[-1]}, parse_coord(words[2])))
        else:
            constraints.append((words[0], "btwn", {words[3], words[5]}))

    to_solve: list[Constraint] = []
    deps = [target]

    while deps:
        d = deps.pop()

        if c0 := next((c for c in constraints if c[0] == d), None):
            c = c0
            constraints.remove(c)
            print(c)
        # No constraint for this location? See if we have an offset constraint we can turn around
        else:
            cinv = next(c for c in constraints if c[1] == "off" and c[2] == {d})
            # TODO: Remove cinv so we don't get in a loop?
            c = (d, "off", {cinv[0]}, (-cinv[3][0], -cinv[3][1]))
            constraints.remove(cinv)
            print("[INV]", c)

        to_solve.append(c)
        deps.extend([d for d in c[2] if d not in locs])

    # TODO: Part 2, real input is not able to trace all constraints here...
    print("need to solve", len(to_solve), "of", len(constraints))
    return

    while target not in locs:
        for n, c in constraints.items():
            if c[1].issubset(locs):
                if c[0] == "off":
                    a = locs[first(c[1])]
                    locs[n] = (a[0] + c[2][0], a[1] + c[2][1])
                else:
                    a, b = locs[c[1].pop()], locs[c[1].pop()]
                    locs[n] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for n in locs:
            constraints.pop(n, None)

    return ",".join(str(int(v)) for v in locs[target])


def prob_1(data: list[str]) -> str:
    return find(data, "SHOVEL")


def prob_2(data: list[str]) -> str:
    # TODO: Part 2 - looking for "X" takes too long. Probably processing lots of unrelated instructions.
    # Build a dependency tree, prune any constraints and locations not related to it, and try again?
    return find(data, "X")


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
