"""https://adventofcode.com/2026/day/10"""

from collections import deque
from math import prod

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


def solve(grid: list[str]) -> int:
    pass


def prob_1(data: list[str]) -> int:
    breaks = [-1] + [i for i, line in enumerate(data) if line == ""]
    grids = [data[breaks[i] + 1 : breaks[i + 1]] for i in range(len(breaks) - 1)]
    return prod(solve(g) for g in grids)

    grid = [list(row) for row in data]
    bots = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "@"]
    shelters = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "S"]

    for x, y in bots:
        grid[y][x] = "."

    # All the examples and inputs have each robot isolated with its own shelter, so no need to
    # monnitor robot interactions. Just do them one at a time.
    path: dict[int, list[str]]

    for i in range(len(bots)):
        visited = {bots[i]}
        # (cell, path)
        q: deque[tuple[tuple[int, int], list[tuple[int, int]]]] = deque([(bots[i], [])])

        while q:
            p0, c = q.popleft()

            for d in DIRS.values():
                # Find next intersection - go this direction until one of the orthogonal spaces is free,
                # we hit a wall, or we hit a visited intersection
                ortho = ((d[1], d[0]), (-d[1], -d[0]))
                p = p0
                while p1 := (p[0] + d[0], p[1] + d[1]):
                    if p1 in visited:
                        p = p0
                        break
                    elif grid[p1[1]][p1[0]] == "#":
                        p = p0
                        break
                    elif grid[p1[1]][p1[0]] == "@":
                        path[i]

    return 0


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
