"""https://adventofcode.com/2026/day/3"""

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def prob_1(data: list[str]) -> int:
    trees = sorted((x, y) for y, row in enumerate(data) for x, c in enumerate(row) if c == "#")
    count = 0

    for tl in trees:
        for tr in (tr for tr in trees if tr[1] == tl[1] and tr[0] > tl[0]):
            y1 = tr[1] + tr[0] - tl[0]
            if (tr[0], y1) in trees and (tl[0], y1) in trees:
                count += 1

    return count


def prob_2(data: list[str]) -> int:
    # TODO: Similar to above, but for each tree look at all trees with >x and >y,
    # note the dx and dy, then look for a bottom-right corner (-dy, dx from tr) and bottom-left corner (-dy, dx from tl)

    trees = sorted((x, y) for y, row in enumerate(data) for x, c in enumerate(row) if c == "#")
    count = 0

    for tl in trees:
        for tr in (tr for tr in trees if tr[1] > tl[1] and tr[0] >= tl[0]):
            dx, dy = tr[0] - tl[0], tr[1] - tl[1]
            if (tr[0] - dy, tr[1] + dx) in trees and (tl[0] - dy, tl[1] + dx) in trees:
                count += 1

    return count


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
