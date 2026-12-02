"""https://adventofcode.com/2018/day/17"""

import re
from dataclasses import dataclass

from aoclib.runner import solve
from PIL import Image

# Input file path (or pass with -i <path>)
INPUT = "input.ex2.txt"

# Part to solve, 1 or 2 (or pass with -p <1|2|all>)
PART = 1


pattern = re.compile("(x|y)=(\\d+), .=(\\d+)\\.\\.(\\d+)", flags=re.MULTILINE)


@dataclass(frozen=True, slots=["x", "y"])
class Cell:
    x: int
    y: int

    def above(self):
        return Cell(self.x, self.y - 1)

    def below(self):
        return Cell(self.x, self.y + 1)

    def left(self):
        return Cell(self.x - 1, self.y)

    def right(self):
        return Cell(self.x + 1, self.y)

    def __repr__(self) -> str:
        return f"{self.x},{self.y}"


def draw(grid: dict[Cell, str]):
    xs, ys = [c.x for c in grid], [c.y for c in grid]
    xrange = range(min(xs), max(xs) + 1)
    yrange = range(min(ys), max(ys) + 1)
    for y in yrange:
        row: list[str] = []
        for x in xrange:
            if (c := Cell(x, y)) in grid:
                row.append(grid[c])
            else:
                row.append(".")
        print("".join(row))


def draw_img(grid: dict[Cell, str], highlight: Cell | None):
    xs, ys = [c.x for c in grid], [c.y for c in grid]
    xrange = range(min(xs), max(xs) + 1)
    yrange = range(min(ys), max(ys) + 1)
    img = Image.new("RGB", (len(xrange), len(yrange)))
    px = img.load()

    def color(cell: Cell):
        return ((96, 96, 255) if c == highlight else (64, 64, 255)) if grid[c] == "~" else (128, 128, 128)

    for y in yrange:
        for x in xrange:
            if (c := Cell(x, y)) in grid:
                px[(x - xrange.start, y - yrange.start)] = color(c)

    img.save("tmp.png")


def _set(cells: dict[Cell, str], cell: Cell, str: str):
    cells[cell] = str
    # draw_img(cells, cell)


# TODO: still problems with little U entirely contained within big U -
# should not stop filling boundaries at original source point, should be
# allowed to go above!
def prob_1(data: list[str]) -> int:
    cells: dict[Cell, str] = {}
    for m in pattern.finditer("\n".join(data)):
        xy = (int(m.group(2)), range(int(m.group(3)), int(m.group(4)) + 1))
        for i in xy[1]:
            cells[Cell(xy[0], i) if m.group(1) == "x" else Cell(i, xy[0])] = "#"

    yrange = range(min(c.y for c in cells), max(c.y for c in cells) + 1)

    sources = {Cell(500, 0)}
    while sources:
        src = sources.pop()
        print("Processing source", src)

        # Fill down until we hit something
        c = src
        while c.y < yrange.stop - 1 and (n := c.below()) not in cells:
            c = n
            _set(cells, c, "~")

        if c.y < yrange.stop - 1:
            overflow = False
            while not overflow and c.y >= src.y:
                left = right = c

                # Flow left (looking for wall or overflow)
                while (left := left.left()) not in cells:
                    _set(cells, left, "~")
                    if (n := left.below()) not in cells:
                        print("Found source", left)
                        sources.add(n.above())
                        overflow = True
                        break

                # Flow right (looking for wall or overflow)
                while (right := right.right()) not in cells:
                    _set(cells, right, "~")
                    if (n := right.below()) not in cells:
                        print("Found source", right)
                        sources.add(n.above())
                        overflow = True
                        break

                print(left, " <-> ", right)
                c = c.above()

    draw_img(cells, None)
    return len([c for c, v in cells.items() if v == "~" and c.y >= yrange.start])


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
