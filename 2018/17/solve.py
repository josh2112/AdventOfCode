"""https://adventofcode.com/2018/day/17"""

import re
import subprocess

from aoclib.runner import solve
from PIL import Image, ImageShow

# Input file path (or pass with -i <path>)
INPUT = "input.ex.txt"

# Part to solve, 1 or 2 (or pass with -p <1|2|all>)
PART = 1


class PaintViewer(ImageShow.Viewer):
    format = "PNG"

    def show_file(self, path, **options):
        subprocess.Popen(["mspaint", path])
        return 1


ImageShow.register(PaintViewer(), order=-1)


pattern = re.compile("(x|y)=(\\d+), .=(\\d+)\\.\\.(\\d+)", flags=re.MULTILINE)


def draw(grid: dict[tuple[int, int], str]):
    xs, ys = [k[0] for k in grid], [k[1] for k in grid]
    xrange = range(min(xs), max(xs) + 1)
    yrange = range(min(ys), max(ys) + 1)
    for y in yrange:
        row: list[str] = []
        for x in xrange:
            if (x, y) in grid:
                row.append(grid[(x, y)])
            else:
                row.append(".")
        print("".join(row))


def draw_img(grid: dict[tuple[int, int], str]):
    xs, ys = [k[0] for k in grid], [k[1] for k in grid]
    xrange = range(min(xs), max(xs) + 1)
    yrange = range(min(ys), max(ys) + 1)
    img = Image.new("RGB", (len(xrange), len(yrange)))
    px = img.load()

    for y in yrange:
        for x in xrange:
            if (x, y) in grid:
                px[(x - xrange.start, y - yrange.start)] = (64, 64, 255) if grid[(x, y)] == "~" else (128, 128, 128)

    img.show()


# 814 is too low
# Getting confused on inner 'U' within outer 'U'... see ex2
def prob_1(data: list[str]) -> int:
    grid: dict[tuple[int, int], str] = {}
    for m in pattern.finditer("\n".join(data)):
        xy = (int(m.group(2)), range(int(m.group(3)), int(m.group(4)) + 1))
        for i in xy[1]:
            grid[(xy[0], i) if m.group(1) == "x" else (i, xy[0])] = "#"

    yrange = range(min(k[1] for k in grid), max(k[1] for k in grid) + 1)

    sources = [(500, 0)]
    while sources:
        src = sources.pop()
        print("Processing spring", src)
        while src[1] + 1 < yrange.stop and (src[0], src[1] + 1) not in grid:
            d = src
            # Drop until we hit something
            while d[1] + 1 < yrange.stop and (n := (d[0], d[1] + 1)) and n not in grid:
                d = n

            print("dropped to", d)
            grid[d] = "~"

            if d[1] + 1 >= yrange.stop:
                # Fill straight up to the source
                d = src
                grid[d] = "~"
                while (n := (d[0], d[1] + 1)) and n not in grid:
                    grid[n] = "~"
                    d = n
                break

            overflow = False

            # Find left and right borders
            lb = (d[0] - 1, d[1])
            while lb not in grid:
                grid[lb] = "~"
                ld = (lb[0], lb[1] + 1)
                if ld in grid:
                    lb = (lb[0] - 1, d[1])
                else:
                    print("new spring:", lb)
                    sources.append(lb)
                    overflow = True
                    break

            rb = (d[0] + 1, d[1])
            while rb not in grid:
                grid[rb] = "~"
                rd = (rb[0], rb[1] + 1)
                if rd in grid:
                    rb = (rb[0] + 1, d[1])
                else:
                    print("new spring:", rb)
                    sources.append(rb)
                    overflow = True
                    break

            if overflow:
                # Fill straight up to the source
                d = src
                grid[d] = "~"
                while (n := (d[0], d[1] + 1)) and n not in grid:
                    grid[n] = "~"
                    d = n

    draw_img(grid)
    return len([k for k, v in grid.items() if v == "~" and k != (500, 0)])


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
