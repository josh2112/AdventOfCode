"""https://adventofcode.com/2026/day/7"""

from collections.abc import Iterable, Sequence

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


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

    def to_matrix_row(self, unknowns: Iterable[str], knowns: list[tuple[float, str]]) -> list[float]:
        return [v[0] if (v := next((v for v in self.left if v[1] == n), None)) else 0 for n in unknowns] + [
            sum(v[0] * n[0] if (v := next((v for v in self.right if v[1] == n[1]), None)) else 0 for n in knowns)
        ]


class GaussianElimination:
    def __init__(self, matrix: Sequence[Sequence[int | float]], upward_elim: bool = True):
        """upward_elim = Whether to apply the elimination step to rows before the pivot row. If we only care about
        one variable and it's last in the equations, we can skip it."""
        self.matrix = [[float(col) for col in row] for row in matrix]
        self.upward_elim = upward_elim

    def __str__(self) -> str:
        return "\n".join("".join(f"{i:5}" for i in row) for row in self.matrix)

    def rref(self):
        m = self.matrix
        pivot = 0
        w, h = len(m[0]), len(m)
        for col in range(w - 1):
            row = next((r for r in range(pivot, h) if m[r][col] != 0), None)
            if row is not None:
                # Swap with pivot row
                m[row], m[pivot] = m[pivot], m[row]
                # Normalize pivot
                m[pivot] = [v / m[pivot][col] for v in m[pivot]]
                # Elminate pivot from all other rows
                for r in range(0 if self.upward_elim else row + 1, h):
                    if r != pivot:
                        m[r] = [m[r][c] - m[pivot][c] * m[r][col] for c in range(w)]
                pivot += 1


def find(target: str, data: list[str]) -> str:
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
            # A is x,y from B  -->  Ax - Bx = x, Ay - By = y
            a, (x, y), b = words[0], parse_coord(words[2]), words[-1]
            eqs_x.append(Equation([(1, a), (-1, b)], [(x, "")]))
            eqs_y.append(Equation([(1, a), (-1, b)], [(y, "")]))
            all_vars.update((a, b))
        else:
            # A is between B and C  -->  B + C - 2A = 0
            a, b, c = words[0], words[3], words[5]
            eqs_x.append(Equation([(1, b), (1, c), (-2, a)], [(0, "")]))
            eqs_y.append(Equation([(1, b), (1, c), (-2, a)], [(0, "")]))
            all_vars.update((a, b, c))

    unknowns = list(all_vars.difference(knowns).difference([target])) + [target]

    for eq in eqs_x + eqs_y:
        eq.balance(list(knowns) + [""])

    known_x = [(v[0], k) for k, v in knowns.items()] + [(1, "")]
    system_x = [eq.to_matrix_row(unknowns, known_x) for eq in eqs_x]
    mx = GaussianElimination(system_x, upward_elim=False)
    mx.rref()

    known_y = [(v[1], k) for k, v in knowns.items()] + [(1, "")]
    system_y = [eq.to_matrix_row(unknowns, known_y) for eq in eqs_y]
    my = GaussianElimination(system_y, upward_elim=False)
    my.rref()

    t = len(unknowns) - 1
    return f"{int(next(r for r in mx.matrix if r[t] == 1)[-1])},{int(next(r for r in my.matrix if r[t] == 1)[-1])}"


if __name__ == "__main__":
    solve(__file__, PART, INPUT, lambda d: find("SHOVEL", d), lambda d: find("X", d))
