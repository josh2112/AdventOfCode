"""https://adventofcode.com/2026/day/12"""

import sys
from collections import defaultdict
from heapq import heappop, heappush

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1

# (recursive, plain, best cost (lt, tr, rb, bl, lr, tb))
Room = tuple[list[str], list[str], dict[str, int]]
Coord = tuple[int, int]


def dist(p0: Coord, p1: Coord) -> int:
    return abs(p0[0] - p1[0]) + abs(p0[1] - p1[1])


def dir_to_coord(d: str, length: int) -> Coord:
    match d:
        case "l" | "r":
            return (0 if d == "l" else length - 1, length // 2)
        case "t" | "b":
            return (length // 2, 0 if d == "t" else length - 1)
        case _:
            raise ValueError


def a_star(grid: list[str], sg: str) -> int:
    length = len(grid[0])
    start, goal = dir_to_coord(sg[0], length), dir_to_coord(sg[1], length)
    best_cost: defaultdict[Coord, int] = defaultdict(lambda: sys.maxsize)
    visited: set[Coord] = set()

    print("start, goal = ", start, goal)

    # (total est cost (f), cost so far (g), current cell)
    q: list[tuple[int, int, Coord]] = [(dist(start, goal), 0, start)]

    while q:
        t, c0, p0 = heappop(q)

        if p0 == goal:
            return int(t)

        if p0 in visited:
            continue

        visited.add(p0)

        for d in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            p1 = (p0[0] + d[0], p0[1] + d[1])
            if p1[0] < 0 or p1[0] >= length or p1[1] < 0 or p1[1] >= length or grid[p1[1]][p1[0]] == "#":
                continue

            if p1 not in visited:
                c1 = c0 + 1

                if c1 < best_cost[p1]:
                    best_cost[p1] = c1
                    heappush(q, (c1 + dist(p1, goal), c1, p1))

    return int(sys.maxsize)


def parse(data: list[str]) -> dict[str, Room]:
    rooms: dict[str, Room] = {}

    breaks = [0] + [i + 2 for i in range(len(data) - 1) if not data[i] and not data[i + 1]]

    for b in breaks:
        name = data[b].split('"')[1]
        div = data.index("", b + 2)
        rec = data[b + 2 : div]
        plain = data[div + 1 : div + 1 + len(rec)]
        cost = {pair: a_star(plain, pair) for pair in ("lt", "tr", "rb", "bl", "lr", "tb")}
        rooms[name] = (rec, plain, cost)
        print(name, ": ", cost)

    return rooms


def prob_1(data: list[str]) -> int:
    rooms = parse(data)

    return 0


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
