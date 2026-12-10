"""https://adventofcode.com/2026/day/7"""

from typing import Literal

from aoclib.runner import solve
from more_itertools import first

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 2


Constraint = (
    tuple[str, Literal["offset"], set[str], tuple[int, int]]  # offset: (node, _, {offset_from}, delta)
    | tuple[str, Literal["between"], set[str]]  # between: (node, _, {dep_a, dep_b})
)


class Node:
    def __init__(self, constraints: set[Constraint]):
        self.choices = constraints
        self.next()

    def next(self):
        if self.choices:
            self.constraint = self.choices.pop()
            return True
        return False


def find(target: str, data: list[str]) -> str:
    def parse_coord(word: str) -> tuple[int, int]:
        x, y = map(int, word.split("at ")[-1].split(","))
        return (x, y)

    locs: dict[str, tuple[float, float]] = {}
    constraints: list[Constraint] = []

    for words in (line.split() for line in data):
        if "at" in words:
            locs[words[0]] = parse_coord(words[3])
        elif "from" in words:
            constraints.append((words[0], "offset", {words[-1]}, parse_coord(words[2])))
        else:
            constraints.append((words[0], "between", {words[3], words[5]}))

    d = target
    node = Node(
        {c for c in constraints if c[0] == d or (c[1] == "offset" and c[2] == {d}) or (c[1] == "between" and d in c[2])}
    )

    while deps:
        d = deps.pop()

        if c := next((c for c in constraints if c[0] == d), None):
            constraints.remove(c)
            print(c)
        # No constraint for this location? See if we have an offset constraint we can turn around
        elif c := next((c for c in constraints if c[1] == "offset" and c[2] == {d}), None):
            constraints.remove(c)
            c = (d, "offset", {c[0]}, (-c[3][0], -c[3][1]))
            print("[INV]", c)

        if c:
            to_solve.append(c)
            deps.extend([d for d in c[2] if d not in locs])
        else:
            print("No constraint for", d)
            while True:
                # Back up to previous constraint
                d = to_solve.pop()[0]
                # Look for an "X is between d and Y". Once we have X and Y we can solve for D.
                if c := next((c for c in constraints if c[1] == "between" and d in c[2]), None):
                    to_solve.append(c)
                    deps.extend([c[0], *(c[2] - {d})])
                    break

    # TODO: Part 2, real input is not able to trace all constraints here...
    print("need to solve", len(to_solve), "of", len(constraints))
    return

    while target not in locs:
        for c in constraints:
            if c[2].issubset(locs):
                if c[1] == "offset":
                    a = locs[first(c[2])]
                    locs[c[0]] = (a[0] + c[3][0], a[1] + c[3][1])
                else:
                    a, b = locs[c[2].pop()], locs[c[2].pop()]
                    locs[c[0]] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        constraints = [c for c in constraints if c[0] not in locs]

    return ",".join(str(int(v)) for v in locs[target])


def prob_1(data: list[str]) -> str:
    return find("SHOVEL", data)


def prob_2(data: list[str]) -> str:
    # TODO: Part 2 - looking for "X" takes too long. Probably processing lots of unrelated instructions.
    # Build a dependency tree, prune any constraints and locations not related to it, and try again?
    return find("X", data)


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
