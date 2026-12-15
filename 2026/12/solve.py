"""https://adventofcode.com/2026/day/12"""

import heapq
from collections.abc import Callable, Generator
from dataclasses import dataclass
from functools import cache
from typing import TypeVar

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.ex.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1

DIRS = ((-1, 0), (0, -1), (1, 0), (0, 1))

type Coord = tuple[int, int]


@dataclass
class Room:
    recursive: list[str]
    plain: list[str]
    door_to_door: dict[tuple[(Coord, Coord)], float]


TNode = TypeVar("TNode")


def shortest_paths[TNode](
    start: TNode, neighbors: Callable[[TNode], Generator[tuple[TNode, float]]]
) -> dict[TNode, float]:
    best_cost = {start: 0.0}
    frontier = [(0.0, start)]
    while frontier:
        c0, p0 = heapq.heappop(frontier)
        if c0 == best_cost[p0]:
            for p1, cost in neighbors(p0):
                c1 = c0 + cost
                if p1 not in best_cost or c1 < best_cost[p1]:
                    best_cost[p1] = c1
                    heapq.heappush(frontier, (c1, p1))
    return best_cost


def door_for_dir(dir: Coord, length: int) -> Coord:
    # Returns middle point on wall indicated by dir for grid with length length
    # ex: wall (-1,0) length 4 => (0,2)
    half = length // 2
    return (half + half * dir[0], half + half * dir[1])


def parse(data: list[str]) -> dict[str, Room]:
    rooms: dict[str, Room] = {}

    breaks = [0] + [i + 2 for i in range(len(data) - 1) if not data[i] and not data[i + 1]]

    for b in breaks:
        name = data[b].split('"')[1]
        div = data.index("", b + 2)
        rec = data[b + 2 : div]
        plain = data[div + 1 : div + 1 + len(rec)]

        length = len(plain)

        def neighbors(c: Coord, grid: list[str] = plain, length: int = length) -> Generator[tuple[Coord, float]]:
            for n in [(c[0] + x, c[1] + y) for x, y in DIRS]:
                if n[0] in range(length) and n[1] in range(length) and grid[n[1]][n[0]] != "#":
                    yield n, 1

        doors = {d: door_for_dir(d, length) for d in DIRS}

        # Best cost between every pair of doors in this room
        door_to_door: dict[tuple[Coord, Coord], float] = {}

        for k1, v1 in doors.items():
            costs = shortest_paths(v1, neighbors)
            door_to_door.update({(k1, k2): costs[v2] for k2, v2 in doors.items() if k2 != k1 and v2 in costs})

        rooms[name] = Room(rec, plain, door_to_door)
        # print(f"{name}: {door_to_door}")

    return rooms


def prob_1(data: list[str]) -> int:
    rooms = parse(data)

    @cache
    def distances(name: str, level: int) -> dict[tuple[Coord, Coord], float]:
        if not level:
            return rooms[name].door_to_door

        rec = rooms[name].recursive

        # door-to-door distances for room 'n' one level down
        dists_per_room = {n: distances(n, level - 1) for n in set("".join(rec))}
        room_len = len(rec)

        @cache
        def neighbors(node: tuple[Coord, Coord]) -> Generator[tuple[tuple[Coord, Coord], float]]:
            # x,y location in recursive room, door vector
            c1, d1 = node
            for d2 in DIRS:
                n = rec[c1[1]][c1[0]]
                if d2 != d1 and (d1, d2) in dists_per_room[n]:
                    yield ((c1, d2), dists_per_room[n][d1, d2])
            # is there a room adjacent to (c1,d1)? if so, can get to opposite door in 1 hop
            c2 = (c1[0] + d1[0], c1[1] + d1[1])
            if c2[0] in range(room_len) and c2[1] in range(room_len):
                yield ((c2, (-d1[0], -d1[1])), 1)

        door_to_door: dict[tuple[Coord, Coord], float] = {}

        doors = {d: door_for_dir(d, room_len) for d in DIRS}

        for k1, v1 in doors.items():
            costs = shortest_paths((v1, k1), neighbors)
            door_to_door.update(
                {(k1, k2): costs[(v2, k2)] for k2, v2 in doors.items() if k2 != k1 and (v2, k2) in costs}
            )

        return door_to_door

    return distances("T", 2)


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
