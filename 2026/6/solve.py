"""https://adventofcode.com/2026/day/6"""

from collections import defaultdict, deque
from math import sqrt

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def prob_1(data: list[str]) -> int:
    nodes: defaultdict[str, list[str]] = defaultdict(list)
    for vals in [line.replace("-", ",").split(",") for line in data]:
        nodes[vals[0]].extend(vals[1:])
        for v in vals[1:]:
            nodes[v].append(vals[0])

    # Find the 4 corners (nodes with only 2 other connections)
    # Find 2 opposite corners (from 1st corner, trace perimeter until 3rd corner is found)
    
    # Find shortest path between the 2 corners. Middle node will be middle of grid.
    # This might be too much work especially since we have to remember the whole path.

    side_len = sqrt(len(nodes))
    corners = [k for k, v in nodes.items() if len(v) == 2]
    edges = corners[1:] + [k for k, v in nodes.items() if len(v) == 3]

    walk = [corners[0][0], nodes[corners[0][0]][0]]
    walk_len = side_len * 2 - 1
    while (n := next((k for k in nodes[walk[-1]] if k in edges and k not in walk), None)) and len(walk) < walk_len:
        walk.append(n)

    print(walk)

    # 
    q: deque[list[int]] = deque([walk[0]])
    while q:
        path = q.popleft()
        nodes[path[-1]]


    return 0


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
