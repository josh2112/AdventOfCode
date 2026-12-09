"""https://adventofcode.com/2026/day/8"""

from aoclib.runner import solve

# Input file path (or override with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or override with -p <1|2|all>)
PART = 1


def find_password(data: list[str], part2: bool = False) -> str:
    pwd, a, b = [line.split(": ")[1] for line in data]
    start, ln = int(a) - 1 + (100000000000000 if part2 else 0), int(b)

    indices = [len(pwd)]
    last = indices[-1]
    while last + ln < start:
        last += len(indices)
        indices.append(last)

    # Rather than figure out every step needed to calculate every other step to get us the answer,
    # just figure out the steps containing the answer, and the HIGHEST step containing any of those steps. Then
    # calculate all lower ones.

    # Find the steps cotnaining the answer, which will be the last X in indices.
    steps = list(
        range(
            next(i for i in range(len(indices) - 1, -1, -1) if indices[i] <= start),
            len(indices),
        )
    )

    max_step = next(i for i, v in enumerate(indices) if v + i >= (max(steps) << 1))

    # Build the first [0..max_step] steps of the password
    # - Building and joining big strings is incredibly slow; better to store as char list and join at end
    lower = [*pwd, pwd[0]]
    for i in range(max_step + 1):
        lower.extend(lower[i << 1 : i - 1 : -1])

    # Build the upper part
    upper: list[str] = []
    for i in steps:
        upper.extend(lower[i : i + i + 1][::-1])

    start -= indices[steps[0]]
    return "".join(upper[start : start + ln])


if __name__ == "__main__":
    solve(__file__, PART, INPUT, lambda d: find_password(d), lambda d: find_password(d, True))
