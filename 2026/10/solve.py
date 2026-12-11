"""https://adventofcode.com/2026/day/10"""

from collections import deque

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1

DIRS = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


def prob_1(data: list[str]) -> int:
    grid = [list(row) for row in data]
    bots = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "@"]
    shelters = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "S"]

    for x, y in bots:
        grid[y][x] = "."

    # Basic BFS to start
    # Then figure out if any robots will collide. If so... dunno?
    path: dict[int, list[str]]

    for i in range(len(bots)):
        visited = {bots[i]}
        q = deque([(bots[i], 0)])

        while q:
            p0, cost = q.popleft()

            for d in DIRS.values():
                # Find next intersection - go this direction until one of the orthogonal spaces is free,
                # we hit a wall, or we hit a visited intersection
                ortho = ((d[1], d[0]), (-d[1], -d[0]))
                p = p0
                while p1 := (p[0] + d[0], p[1] + d[1]):
                    if p1 in visited:
                        p = p0
                        break
                    if grid[p1[1]][p1[0]] == '#':
                        p = p0
                        break
                    elif grid

    return 0


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
