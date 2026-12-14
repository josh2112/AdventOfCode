"""https://adventofcode.com/2026/day/11"""

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def prob_1(data: list[str]) -> int:
    acc = 2026
    for line in data:
        parts = line.split()[2:]
        v, c = int(parts[2] if parts[1] == "+" else parts[0]), int(parts[6]) if len(parts) > 3 else None
        if (c and (acc > c if parts[5] == ">" else acc < c)) or not c:
            acc = (acc + v) if parts[1] == "+" else (v - acc)
    return acc


type Range = tuple[int, int]


def clip_start(ranges: list[Range], limit: int) -> list[Range]:
    # Clip start value for ranges starting at or above limit, discard ranges wholly below limit
    return [(max(a, limit), b) for a, b in ranges if b >= limit]


def clip_end(ranges: list[Range], limit: int) -> list[Range]:
    # Clip end value for ranges ending at or below limit, discard ranges wholly above limit
    return [(a, min(b, limit)) for a, b in ranges if a <= limit]


def merge(ranges: list[Range]) -> list[Range]:
    merged: list[Range] = []
    for a, b in sorted(ranges):
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))

    return merged


def prob_2(data: list[str]) -> int:
    ranges: list[Range] = [(2026, 2026)]
    
    for line in reversed(data):
        parts = line.split()[2:]
        v, c = int(parts[2] if parts[1] == "+" else parts[0]), int(parts[6]) if len(parts) > 3 else None
        if parts[1] == "+":
            new_ranges = [(a - v, b - v) for a, b in ranges]
        else:
            new_ranges = [(v - b, v - a) for a, b in ranges]
        if c:
            if parts[5] == ">":
                # Keep modified ranges only where > c, keep original ranges only where <= c
                ranges = clip_start(new_ranges, c + 1) + clip_end(ranges, c)
            else:
                # Keep modified ranges only where < c, keep original ranges only where >= c
                ranges = clip_end(new_ranges, c - 1) + clip_start(ranges, c)
        else:
            ranges = new_ranges
        ranges = merge(ranges)

    return sum(b - a + 1 for a, b in ranges)


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
