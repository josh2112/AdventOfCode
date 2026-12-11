"""https://adventofcode.com/2026/day/7"""

from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction as fr
from typing import Literal

from aoclib.runner import solve
from more_itertools import first

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 2


Constraint = (
    tuple[str, Literal["offset"], set[str], tuple[int, int]]  # offset: (node, _, {offset_from}, delta)
    | tuple[str, Literal["between"], set[str]]  # between: (node, _, {dep_a, dep_b})
)


class Equation:
    def __init__(self, left: list[tuple[float, str]], right: list[tuple[float, str]]):
        self.left, self.right = left, right
        self.vars = {v[1] for v in left + right if v[1] != ""}

    def balance(self, knowns: Iterable[str]):
        # Move all unknowns to the left side, move all knows to the right side, flippping signs
        while v := next((v for v in self.right if v[1] not in knowns), None):
            self.right.remove(v)
            self.left.append((-v[0], v[1]))
        while v := next((v for v in self.left if v[1] in knowns), None):
            self.left.remove(v)
            self.right.append((-v[0], v[1]))

        # Sum matching vars on each side
        self.left = [
            v
            for v in [(sum(v[0] for v in self.left if v[1] == name), name) for name in {v[1] for v in self.left}]
            if v[0] != 0
        ]
        self.right = [
            v
            for v in [(sum(v[0] for v in self.right if v[1] == name), name) for name in {v[1] for v in self.right}]
            if v[0] != 0
        ]

    def __repr__(self) -> str:
        return " = ".join(
            " ".join(f"{'+' if v[0] > 0 else '-'} {abs(v[0])}{v[1]}" for v in side) for side in (self.left, self.right)
        )

    def to_matrix_row(self, unknowns: Iterable[str], knowns: list[tuple[float, str]]) -> list[fr]:
        return [fr(v[0]) if (v := next((v for v in self.left if v[1] == n), None)) else fr(0) for n in unknowns] + [
            fr(sum(v[0] * n[0] if (v := next((v for v in self.right if v[1] == n[1]), None)) else 0 for n in knowns))
        ]


class GaussianElimination:
    def __init__(self, matrix: list[list[fr]]):
        self.matrix = matrix

    def __str__(self) -> str:
        return "\n".join("".join(f"{i:5}" for i in row) for row in self.matrix)

    def solve(self) -> list[fr]:
        # Using the xth row, eliminate the xth variable from all following rows.
        m = self.matrix
        for i in range(len(m) - 1):
            for r in range(i + 1, len(m)):
                if m[i][i] == 0:
                    # Pivot element is zero. Swap with first row that is nonzero here.
                    j = next(j for j in range(i + 1, len(m)) if m[j][i] != 0)
                    # print(f"Swap rows {i+1} and {j+1}")
                    tmp = m[j]
                    m[j] = m[i]
                    m[i] = tmp
                else:
                    s = -m[r][i] / m[i][i]
                    # print(f"Add row {i+1} * {s} to row {r+1}:")
                    for j in range(len(m[r])):
                        m[r][j] += s * m[i][j]

        if all(i == 0 for i in m[-1][:-1]):
            raise ArithmeticError("Dependent system, no solution")

        v: list[fr] = [fr(0)] * len(m)

        for i in range(len(v) - 1, -1, -1):
            for j in range(i + 1, len(m)):
                m[i][-1] -= m[i][j] * v[j]
            v[i] = m[i][len(v)] / m[i][i]

        return v


def find(target: str, data: list[str]) -> str:
    def parse_coord(word: str) -> tuple[int, int]:
        x, y = map(int, word.split("at ")[-1].split(","))
        return (x, y)

    locs: dict[str, tuple[float, float]] = {}
    constraints: list[Constraint] = []

    for words in (line.split() for line in data):
        if "at" in words:
            locs[words[0]] = parse_coord(words[3])
        elif "from" in words:
            constraints.append((words[0], "offset", {words[-1]}, parse_coord(words[2])))
        else:
            constraints.append((words[0], "between", {words[3], words[5]}))

    while target not in locs:
        used: list[Constraint] = []

        for c in constraints:
            if c[2].issubset(locs):
                used.append(c)
                if c[1] == "offset":
                    a, d = locs[first(c[2])], c[3]
                    locs[c[0]] = (a[0] + d[0], a[1] + d[1])
                else:
                    a, b = locs[c[2].pop()], locs[c[2].pop()]
                    locs[c[0]] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

            elif c[0] in locs:
                if c[1] == "offset":
                    used.append(c)
                    a, d = locs[c[0]], c[3]
                    locs[first(c[2])] = (a[0] - d[0], a[1] - d[1])
                else:
                    # If we have the node and one of the dependencies, we can solve
                    if d := next((d for d in c[2] if d in locs), None):
                        used.append(c)
                        m, e = locs[c[0]], locs[d]
                        # Vector from end to middle
                        delta = (m[0] - e[0], m[1] - e[1])
                        d = next(d for d in c[2] if d not in locs)
                        locs[d] = (m[0] + delta[0], m[1] + delta[1])

        solved_locs: dict[str, tuple[float, float]] = {}
        for loc in locs:  # noqa: PLC0206 gonna use very few of these values!
            # Do we have a between constraint for this loc, and
            # an offset constraint relating the between dependencies?
            # Ex: A is betwen B and C... B is x,x from C
            if (btwn := next((c for c in constraints if c[0] == loc and c[1] == "between"), None)) and (
                off := next((c for c in constraints if c[1] == "offset" and ({c[0]} | c[2]) == btwn[2]), None)
            ):
                used.extend((btwn, off))
                # c -> a -> b
                a = locs[loc]
                delta = (off[3][0] / 2, off[3][1] / 2)
                b = solved_locs[off[0]] = (a[0] + delta[0], a[1] + delta[1])
                c = solved_locs[first(off[2])] = (a[0] - delta[0], a[1] - delta[1])

        locs.update(solved_locs)

        if used:
            constraints = [c for c in constraints if c not in used]
        else:
            # for c in constraints:
            #    print(c)
            for k in sorted(locs):
                print(f"{k}: {locs[k]}")

            raise ValueError(f"{len(constraints)} left, can't solve anything else")

    return ",".join(str(int(v)) for v in locs[target])


def prob_1(data: list[str]) -> str:
    return find("SHOVEL", data)


def prob_2(data: list[str]) -> str:
    def parse_coord(word: str) -> tuple[int, int]:
        x, y = map(int, word.split("at ")[-1].split(","))
        return (x, y)

    knowns: dict[str, tuple[float, float]] = {}
    all_vars: set[str] = set()
    eqs_x: list[Equation] = []
    eqs_y: list[Equation] = []

    for words in (line.split() for line in data):
        if "at" in words:
            knowns[words[0]] = parse_coord(words[3])
        elif "from" in words:
            # A is x,y from B  -->  B+x = Ax, B+y = Ay
            x, y = parse_coord(words[2])
            eqs_x.append(Equation([(1, words[-1]), (x, "")], [(1, words[0])]))
            eqs_y.append(Equation([(1, words[-1]), (y, "")], [(1, words[0])]))
            all_vars.update((words[0], words[-1]))
        else:
            # A is between B and C  -->  C-Ax = Ax-B, C-Ay = Ay-B
            eqs_x.append(Equation([(1, words[5]), (-1, words[0])], [(1, words[0]), (-1, words[3])]))
            eqs_y.append(Equation([(1, words[5]), (-1, words[0])], [(1, words[0]), (-1, words[3])]))
            all_vars.update((words[0], words[3], words[5]))

    @dataclass
    class Node:
        var: str
        prev: Node | None
        can_solve: bool = False

    # We have way more unknowns than equations, and many of those unknowns have nothing to do with our target. Make a
    # tree of dependent variables, then we can eliminate the branches that won't help us solve.
    seen = {"X"}
    nodes: list[Node] = [Node("X", None)]
    q = deque([nodes[0]])

    while q:
        n = q.popleft()
        # Find eqs containing this variable, add any variables from them we don't know about yet
        new_vars = {var for eq in eqs_x for var in eq.vars if n.var in eq.vars} - seen
        for v in new_vars:
            nodes.append(Node(v, n))
            q.append(nodes[-1])
        seen |= new_vars

    for v in knowns:
        if n := next((n for n in nodes if n.var == v), None):
            n.can_solve = True
            while n := n.prev:
                n.can_solve = True

    cluster = {n.var for n in nodes if n.can_solve}

    len_x, len_y = len(eqs_x), len(eqs_y)

    eqs_x = [eq for eq in eqs_x if eq.vars <= cluster]
    eqs_y = [eq for eq in eqs_y if eq.vars <= cluster]

    print("X: old/new", len_x, len(eqs_x))

    for eq in eqs_x + eqs_y:
        eq.balance(list(knowns) + [""])

    unknowns = sorted(cluster.difference(knowns))

    # TODO: Approach would work but it seems we have many variables that have nothing to do with the rest
    # (ex. "G is 0,0 from H" in example) bringing our variable count higher than our equation count. Somehow
    # cluster the variables together by relation, then only solve for the cluster containing our target?
    print("eq vs unknowns:", len(eqs_x), len(unknowns))

    known_x = [(v[0], k) for k, v in knowns.items()] + [(1, "")]
    system_x = [eq.to_matrix_row(unknowns, known_x) for eq in eqs_x]

    print(unknowns)
    print("\n".join(str(r) for r in system_x))

    solution_x = GaussianElimination(system_x).solve()

    known_y = [(v[1], k) for k, v in knowns.items()] + [(1, "")]
    system_y = [eq.to_matrix_row(unknowns, known_y) for eq in eqs_y]
    solution_y = GaussianElimination(system_y).solve()

    return f"{solution_x[unknowns.index('X')]},{solution_y[unknowns.index('X')]}"


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
