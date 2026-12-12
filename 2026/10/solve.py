"""https://adventofcode.com/2026/day/10"""

from collections import defaultdict
from heapq import heappop, heappush
from math import inf, prod

from PIL import Image

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.ex.txt"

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


# Seems that all the examples and inputs have robot/shelter pairs isolated to their own sub-mazes
# part 2: best_cost and visited now track all current robot coordinates together as a state


def astar_parallel(grid: list[str], starts: list[Coord], goals: list[Coord]):
    cnt = range(len(starts))

    # i.e. there is one best cost for each combination of robot coords
    best_cost: defaultdict[tuple[Coord, ...], float] = defaultdict(lambda: inf)
    visited: set[tuple[Coord, ...]] = set()

    # (total est cost (f), cost so far (g), current cell per bot)
    q: list[tuple[float, float, tuple[Coord, ...]]] = [(max(dist(starts[i], goals[i]) for i in cnt), 0, tuple(starts))]

    while q:
        t, c0, p0s = heappop(q)

        if all(p0s[i] == goals[i] for i in cnt):
            print(t)
            return t

        if p0s in visited:
            continue

        visited.add(p0s)

        for d in DIRS.values():
            p1s = tuple((p[0] + d[0], p[1] + d[1]) for p in p0s)

            # Did anyone run into a wall?
            if any(grid[p[1]][p[0]] == "#" for p in p1s):
                if len(goals) == 1:
                    # part 1: don't allow it
                    continue
                else:
                    # part 2: treat as no move
                    p1s = tuple(p1s[i] if grid[p1s[i][1]][p1s[i][0]] != "#" else p0s[i] for i in cnt)

            if p1s not in visited:
                c1 = c0 + 1

                if c1 < best_cost[p1s]:
                    best_cost[p1s] = c1
                    est_costs = [dist(p1s[i], goals[i]) for i in cnt]
                    heappush(q, (c1 + max(est_costs) + 0.01 * sum(est_costs), c1, p1s))

    raise ValueError("No path to goal")


def do_maze_set(grid: list[str], part2: bool) -> int:
    bots = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "@"]
    shelters = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "S"]

    if part2:
        return int(astar_parallel(grid, bots, shelters))
    else:
        return int(sum(astar_parallel(grid, [bots[i]], [shelters[i]]) for i in range(len(bots))))


def prob_1(data: list[str]) -> int:
    breaks = [-1] + [i for i, line in enumerate(data) if line == ""] + [len(data)]
    mazes = [data[breaks[i] + 1 : breaks[i + 1]] for i in range(len(breaks) - 1)]
    return prod(do_maze_set(m, False) for m in mazes)


def prob_2(data: list[str]) -> int:
    breaks = [-1] + [i for i, line in enumerate(data) if line == ""] + [len(data)]
    mazes = [data[breaks[i] + 1 : breaks[i + 1]] for i in range(len(breaks) - 1)]
    return prod(do_maze_set(m, True) for m in mazes)


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
