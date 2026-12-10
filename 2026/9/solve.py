"""https://adventofcode.com/2026/day/9"""

from collections import deque
from time import perf_counter

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 2


def pg(grid: list[list[str]]):
    with open("grid.txt", "w") as f:
        f.writelines("".join(line[1:-1]) + "\n" for line in grid[1:-1])


TILE_FOR_CNX = {"lt": "J", "lr": "-", "lb": "7", "tr": "L", "tb": "|", "rb": "F"}

TILE_FOR_NO_CNX = {"lt": "F", "lr": "|", "lb": "L", "tr": "7", "tb": "-", "rb": "J"}

POSSIBLE_TILES_FOR_CNX = {
    "l": {"tr": "J-", "tb": "J7", "rb": "-7", "trb": "J-7"},
    "t": {"lr": "JL", "lb": "J|", "rb": "L|", "lrb": "L|J"},
    "r": {"lt": "-L", "lb": "-F", "tb": "LF", "ltb": "-LF"},
    "b": {"lt": "|7", "lr": "7F", "tr": "|F", "ltr": "|7F"},
}


def ltrb(c: tuple[int, int]):
    return [(c[0] - 1, c[1]), (c[0], c[1] - 1), (c[0] + 1, c[1]), (c[0], c[1] + 1)]


def score(grid: list[list[str]]) -> int:
    pipe_score = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    return sum(
        pipe_score[c] * (y + 1000 * (x - 1)) for y, line in enumerate(grid) for x, c in enumerate(line) if c in "FJ7L-|"
    )


def solve_tile(c: tuple[int, int], grid: list[list[str]]) -> str:
    """Returns the valid tiles for a coordinate given its neighbors"""
    l, t, r, b = [grid[d[1]][d[0]] for d in ltrb(c)]

    # Mark sides with an explicit connection or no connection (i.e. not '.')
    no_cnx_ltrb = "".join(
        [
            "l" if l in "#7J|" else "",
            "t" if t in "#LJ-" else "",
            "r" if r in "#FL|" else "",
            "b" if b in "#F7-" else "",
        ]
    )

    if tile := TILE_FOR_NO_CNX.get(no_cnx_ltrb):
        return tile

    cnx_ltrb = "".join(
        [
            "l" if l in "FL-" else "",
            "t" if t in "F7|" else "",
            "r" if r in "7J-" else "",
            "b" if b in "LJ|" else "",
        ]
    )

    # Exactly 2 connections?
    if tile := TILE_FOR_CNX.get(cnx_ltrb):
        return tile

    # We can have 1, 3 (invalid) or 4 (invalid) connections here.

    possible_cnx_ltrb = "".join(
        [
            "l" if l == "." else "",
            "t" if t == "." else "",
            "r" if r == "." else "",
            "b" if b == "." else "",
        ]
    )

    try:
        return POSSIBLE_TILES_FOR_CNX[cnx_ltrb][possible_cnx_ltrb]
    except KeyError:
        return ""


TIMES = {"check_loop": 0.0}


def check_loop(c: tuple[int, int], grid: list[list[str]], total_tiles: int) -> bool:
    """Checks for a loop. Follows the pipes, returning false if we hit the start point without
    seeing the whole grid or if we hit a wall (illegal pipe config)."""
    start, length = c, 0

    t = grid[c[1]][c[0]]
    # Pick a direction leading out of the tile
    d = (1, 0) if t in "LF-" else ((0, -1) if t in "J|" else (0, 1))

    while True:
        if c == start and length > 1:
            return length == total_tiles

        length += 1

        c = (c[0] + d[0], c[1] + d[1])
        match grid[c[1]][c[0]]:
            case "L":
                d = (1, 0) if d == (0, 1) else (0, -1)
            case "7":
                d = (0, 1) if d == (1, 0) else (-1, 0)
            case "F":
                d = (1, 0) if d == (0, -1) else (0, 1)
            case "J":
                d = (0, -1) if d == (1, 0) else (-1, 0)
            case ".":
                return True  # Spilled out
            case "#":
                return False  # Hit a wall (illegal pipe configuration)
            case _:
                pass  # | and - require no direction change


def fill_known(data: list[str]) -> list[list[str]]:
    grid = [["#"] * (len(data[0]) + 2), *[["#"] + list(line) + ["#"] for line in data], ["#"] * (len(data[0]) + 2)]
    unknowns = [(x, y) for y, line in enumerate(grid) for x, c in enumerate(line) if c == "."]
    q = deque(unknowns)

    while q:
        c = q.popleft()
        if grid[c[1]][c[0]] != ".":
            continue

        if (t := solve_tile(c, grid)) and len(t) == 1:
            # Re-evaluate unfilled neighbors
            grid[c[1]][c[0]] = t
            q.extend(d for d in ltrb(c) if grid[d[1]][d[0]] == ".")

    return grid


def prob_2(data: list[str]) -> int:
    grid = fill_known(data)
    total_tiles = sum(1 for line in grid for t in line if t != "#")

    class Choice:
        def __init__(self, coord: tuple[int, int], poss: set[str], prev: Choice | None):
            self.depth = prev.depth + 1 if prev else 0
            self.coord, self.poss, self.prev = coord, poss, prev
            # print(f"{self.coord}: Possibilities {self.poss}")

        def choose(self) -> bool:
            """Finds the next valid tile that doesn't create a loop"""
            while self.poss:
                p = self.poss.pop()
                grid[self.coord[1]][self.coord[0]] = p
                t0 = perf_counter()
                result = check_loop(self.coord, grid, total_tiles)
                TIMES["check_loop"] += perf_counter() - t0
                if result:
                    # print(f"{self.coord}: Chose {p}")
                    return True
            # print(f"{self.coord}: No choices for this config!")
            grid[self.coord[1]][self.coord[0]] = "."
            return False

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

    c = next((x, y) for y, line in enumerate(grid) for x, c in enumerate(line) if c == ".")
    node = Choice(c, set(solve_tile(c, grid)), None)
    node.choose()

    while c := next(((x, y) for y, line in enumerate(grid) for x, c in enumerate(line) if c == "."), None):
        node = Choice(c, set(solve_tile(c, grid)), node)
        if not node.choose():
            # print("Failed at depth ", node.depth)
            # Back up until we find a valid alternate config
            while n := node.prev:
                node = n
                if node.choose():
                    break

    return score(grid)


if __name__ == "__main__":
    start = perf_counter()
    try:
        solve(__file__, PART, INPUT, lambda d: score(fill_known(d)), prob_2)
    except KeyboardInterrupt:
        TIMES["total"] = perf_counter() - start
        print("TIMES:")
        for k, v in TIMES.items():
            print(f"  {k}: {v}")
