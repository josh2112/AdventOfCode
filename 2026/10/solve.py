"""https://adventofcode.com/2026/day/10"""

from collections import defaultdict
from heapq import heappop, heappush
from math import inf, prod

from PIL import Image

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1

DIRS = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


def draw(data: list[str]):
    img = Image.new("RGB", (len(data[0]), len(data)), (0, 0, 0))
    px = img.load()
    assert px

    for y, row in enumerate(data):
        for x, c in enumerate(row):
            if c == "#":
                px[x, y] = (0, 0, 255)
            elif c == "@":
                px[x, y] = (0, 255, 0)
            elif c == "S":
                px[x, y] = (255, 255, 0)

    img.show()


Coord = tuple[int, int]


def dist(p0: Coord, p1: Coord) -> int:
    return abs(p0[0] - p1[0]) + abs(p0[1] - p1[1])


def solve_maze(grid: list[str], start: Coord, goal: Coord) -> int:
    best_cost: defaultdict[Coord, float] = defaultdict(lambda: inf)
    visited: set[Coord] = set()

    # (total est cost (f), cost so far (g), current cell)
    q = [(dist(start, goal), 0, start)]

    while q:
        t, c0, p0 = heappop(q)

        if p0 == goal:
            return t

        if p0 in visited:
            continue

        visited.add(p0)

        for p1 in [(p0[0] + d[0], p0[1] + d[1]) for d in DIRS.values()]:
            if p1 not in visited and grid[p1[1]][p1[0]] != "#":
                c1 = c0 + 1

                if c1 < best_cost[p1]:
                    best_cost[p1] = c1
                    heappush(q, (c1 + dist(p1, goal), c1, p1))

    raise ValueError("No path to goal")


def do_maze(grid: list[str]) -> int:
    bots = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "@"]
    shelters = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "S"]

    # Seems that all the examples and inputs have robot/shelter pairs isolated to their own sub-mazes
    return sum(solve_maze(grid, bots[i], shelters[i]) for i in range(len(bots)))


def prob_1(data: list[str]) -> int:
    breaks = [-1] + [i for i, line in enumerate(data) if line == ""] + [len(data)]
    mazes = [data[breaks[i] + 1 : breaks[i + 1]] for i in range(len(breaks) - 1)]
    return prod(do_maze(m) for m in mazes)


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
