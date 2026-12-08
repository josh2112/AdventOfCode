"""https://adventofcode.com/2026/day/8"""

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def prob_1(data: list[str]) -> str:
    pwd, a, b = [line.split(": ")[1] for line in data]
    start, ln = int(a) - 1, int(b)

    i = 0
    while len(pwd) < start + ln + 1:
        pwd += pwd[i : i + i + 1][::-1]
        i += 1

    return pwd[start : start + ln]


def prob_2(data: list[str]) -> int:
    print(data)
    return 0


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
