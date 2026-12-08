"""https://adventofcode.com/2026/day/6"""

from collections import defaultdict
from collections.abc import Callable
from math import sqrt
from typing import cast

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def make_grid(data: list[str], part2: bool = False) -> str | dict[str, tuple[int, int]]:
    tmp: defaultdict[str, list[str]] = defaultdict(list)
    for vals in [line.replace("-", ",").split(",") for line in data]:
        tmp[vals[0]].extend(vals[1:])
        for v in vals[1:]:
            tmp[v].append(vals[0])

    nodes = dict(tmp)
    m = sqrt(len(nodes)) // 2

    corners = [k for k, v in nodes.items() if len(v) == 2]
    perimeter = corners + [k for k, v in nodes.items() if len(v) == 3]

    # Choose a starting corner and direction, then walk the edge until the next corner
    row = [corners[0], nodes[corners[0]][0]]
    while n := next((k for k in nodes[row[-1]] if k in perimeter and k not in row), None):
        row.append(n)
        if n in corners:
            break

    coords = {n: (i, 0) for i, n in enumerate(row)}
    rows = [row]
    unvisited = set(nodes).difference(row)

    # Discover each row by looking for unvisited nodes connecting to corresponding node in previous row
    while unvisited:
        row = [next(k for k in unvisited if n0 in nodes[k]) for n0 in rows[-1]]
        coords.update({n: (i, len(rows)) for i, n in enumerate(row)})
        rows.append(row)
        unvisited.difference_update(row)
        if part2 and {"1", "2", "2026"}.issubset(coords):
            # We only need these three for part 2
            return coords
        elif not part2 and (m, m) in coords.values():
            # For part 1 we can stop at the center
            return next(n for n, c in coords.items() if c == (m, m))

    return coords


def prob_1(data: list[str]) -> str:
    return str(make_grid(data, False))


def prob_2(data: list[str]) -> str:
    grid = cast(dict[str, tuple[int, int]], make_grid(data, True))
    exp1, exp2 = (47, 30), (29, 59)
    act1, act2 = grid["1"], grid["2"]

    vexp = (exp2[0] - exp1[0], exp2[1] - exp1[1])
    vact = (act2[0] - act1[0], act2[1] - act1[1])

    # possible rotate/flip combos
    xforms: list[Callable[[int, int], tuple[int, int]]] = [
        lambda x, y: (x, y),
        lambda x, y: (x, -y),
        lambda x, y: (-x, y),
        lambda x, y: (-x, -y),
        lambda x, y: (y, x),
        lambda x, y: (y, -x),
        lambda x, y: (-y, x),
        lambda x, y: (-y, -x),
    ]

    xform = next(f for f in xforms if f(vact[0], vact[1]) == vexp)

    pt = xform(grid["2026"][0] - act1[0], grid["2026"][1] - act1[1])

    return f"{pt[0] + exp1[0]},{pt[1] + exp1[1]}"


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
