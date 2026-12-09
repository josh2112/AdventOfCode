"""https://adventofcode.com/2026/day/9"""

from collections import deque

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def pg(grid: list[list[str]]):
    for line in grid[1:-1]:
        print("".join(line[1:-1]))


TILE_FOR_CNX = {"lt": "J", "lr": "-", "lb": "7", "tr": "L", "tb": "|", "rb": "F"}

TILE_FOR_NO_CNX = {"lt": "F", "lr": "|", "lb": "L", "tr": "7", "tb": "-", "rb": "J"}

SCORE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def ltrb(c: tuple[int, int]):
    return [(c[0] - 1, c[1]), (c[0], c[1] - 1), (c[0] + 1, c[1]), (c[0], c[1] + 1)]


def score(grid: list[list[str]]) -> int:
    return sum(
        SCORE[c] * (y + 1000 * (x - 1)) for y, line in enumerate(grid) for x, c in enumerate(line) if c in "FJ7L-|"
    )


def fill_known(data: list[str]) -> list[list[str]]:
    grid = [["#"] * (len(data[0]) + 2), *[["#"] + list(line) + ["#"] for line in data], ["#"] * (len(data[0]) + 2)]
    unknowns = [(x, y) for y, line in enumerate(grid) for x, c in enumerate(line) if c == "."]
    q = deque(unknowns)

    while q:
        c = q.popleft()
        if grid[c[1]][c[0]] != ".":
            continue

        l, t, r, b = [grid[d[1]][d[0]] for d in ltrb(c)]

        # Do we have 2 places we can't connect?
        no_cnx_ltrb = "".join(
            [
                "l" if l in "#7J|" else "",
                "t" if t in "#LJ-" else "",
                "r" if r in "#FL|" else "",
                "b" if b in "#F7-" else "",
            ]
        )

        if tile := TILE_FOR_NO_CNX.get(no_cnx_ltrb):
            grid[c[1]][c[0]] = tile
            # Re-evaluate unfilled neighbors
            q.extend(d for d in ltrb(c) if grid[d[1]][d[0]] == ".")
        else:
            # Do we have 2 connections?
            cnx_ltrb = "".join(
                [
                    "l" if l in "FL-" else "",
                    "t" if t in "F7|" else "",
                    "r" if r in "7J-" else "",
                    "b" if b in "LJ|" else "",
                ]
            )
            if tile := TILE_FOR_CNX.get(cnx_ltrb):
                grid[c[1]][c[0]] = tile
                # Re-evaluate neighbors
                q.extend(d for d in ltrb(c) if grid[d[1]][d[0]] == ".")

    return grid


def prob_2(data: list[str]) -> int:
    grid = fill_known(data)

    def possible_tiles(c: tuple[int, int]) -> list[str]:
        l, t, r, b = [grid[d[1]][d[0]] for d in ltrb(c)]
        # We should have at most 1 connection here. If there were 2 it would be
        # filled in already by fill_known().
        cnx_ltrb = "l" if l in "FL-" else "t" if t in "F7|" else "r" if r in "7J-" else "b" if b in "LJ|" else ""
        # We can have 1, 2 or 3 here.
        possible_cnx_ltrb = "".join(
            [
                "l" if l in "." else "",
                "t" if t in "." else "",
                "r" if r in "." else "",
                "b" if b in "." else "",
            ]
        )
        # TODO: Fill possibilities based on cnx and possible_cnx.
        # For example, cnx='l' and possible='rb', could be '-' or '7'

    # While '.'s remaining:
    #   Pick one
    #   Calculate possibilities
    #   Choose one that doesn't cause a loop
    #   Find neighbors, pick one
    #     Calculate possibilities
    #     Choose one that doesn't cause a loop
    #   ...build a chain of (coord, possibilities, tried, chosen)
    #   If we get to a place where every possibillity creates a loop:
    #     Backtrack to previous spot with other possibilities (replacing '.'s)
    #     Choose the other possibility and go from there!

    unknowns = [(x, y) for y, line in enumerate(grid) for x, c in enumerate(line) if c == "."]
    q = deque(unknowns)

    while q:
        c = q.popleft()
        if grid[c[1]][c[0]] != ".":
            continue

        l, t, r, b = [grid[d[1]][d[0]] for d in ltrb(c)]

    return score(grid)


if __name__ == "__main__":
    solve(__file__, PART, INPUT, lambda d: score(fill_known(d)), prob_2)
