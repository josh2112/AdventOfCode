"""https://adventofcode.com/2026/day/7"""

from typing import Literal

from more_itertools import first

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 2


Constraint = (
    tuple[str, Literal["offset"], set[str], tuple[int, int]]  # offset: (node, _, {offset_from}, delta)
    | tuple[str, Literal["between"], set[str]]  # between: (node, _, {dep_a, dep_b})
)


class Node:
    def __init__(self, loc: str, constraints: set[Constraint], prev: Node | None):
        self.loc, self.choices, self.prev = loc, constraints, prev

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

    """d = target
    node = Node(
        d,
        {
            c
            for c in constraints
            if c[0] == d or (c[1] == "offset" and c[2] == {d}) or (c[1] == "between" and d in c[2])
        },
        None,
    )
    node.next()

    while True:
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
    return"""

    while target not in locs:
        used: list[Constraint] = []

        for c in constraints:
            if c[2].issubset(locs):
                used.append(c)
                if c[1] == "offset":
                    a, d = locs[first(c[2])], c[3]
                    locs[c[0]] = (a[0] + d[0], a[1] + d[1])
                else:
                    a, b = locs[c[2].pop()], locs[c[2].pop()]
                    locs[c[0]] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

            elif c[0] in locs:
                if c[1] == "offset":
                    used.append(c)
                    a, d = locs[c[0]], c[3]
                    locs[first(c[2])] = (a[0] - d[0], a[1] - d[1])
                else:
                    # If we have the node and one of the dependencies, we can solve
                    if d := next((d for d in c[2] if d in locs), None):
                        used.append(c)
                        m, e = locs[c[0]], locs[d]
                        # Vector from end to middle
                        delta = (m[0] - e[0], m[1] - e[1])
                        d = next(d for d in c[2] if d not in locs)
                        locs[d] = (m[0] + delta[0], m[1] + delta[1])
        for loc in locs:
            # Do we have a between constraint for this loc, and
            # an offset constraint relating the between dependencies?
            if (btwn := next((c for c in constraints if c[0] == loc and c[1] == "between"), None)) and (
                off := next((c for c in constraints if c[1] == "offset" and ({c[0]} | c[2]) == btwn[2]))
            ):
                # TODO: Solve this bithc

        if used:
            constraints = [c for c in constraints if c not in used]
        else:
            # for c in constraints:
            #    print(c)
            for k in sorted(locs):
                print(f"{k}: {locs[k]}")

            raise ValueError(f"{len(constraints)} left, can't solve anything else")

    return ",".join(str(int(v)) for v in locs[target])


def prob_1(data: list[str]) -> str:
    return find("SHOVEL", data)


def prob_2(data: list[str]) -> str:
    return find("X", data)


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
