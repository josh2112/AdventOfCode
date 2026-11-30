"""https://adventofcode.com/2018/day/16"""

import re
from collections import defaultdict
from enum import StrEnum

from aoclib.runner import solve

# Input file path (or pass with -i <path>)
INPUT = "input.txt"

# Part to solve, 1 or 2 (or pass with -p <1|2|all>)
PART = 1


def parse(data: list[str]):
    pattern = re.compile(
        "Before: \\[(\\d+), (\\d+), (\\d+), (\\d+)\\]\\n(\\d+) (\\d+) (\\d+) (\\d+)\\nAfter:  \\[(\\d+), (\\d+), (\\d+), (\\d+)\\]",
        flags=re.MULTILINE,
    )
    for match in pattern.finditer("\n".join(data)):
        s = list(map(int, match.groups()))
        # opcode, a, b, c, before[], after[]
        yield (s[4], s[5], s[6], s[7], [s[0], s[1], s[2], s[3]], (s[8], s[9], s[10], s[11]))


Opcode = StrEnum(
    "Opcode",
    [
        "addr",
        "addi",
        "mulr",
        "muli",
        "banr",
        "bani",
        "borr",
        "bori",
        "setr",
        "seti",
        "gtir",
        "gtri",
        "gtrr",
        "eqir",
        "eqri",
        "eqrr",
    ],
)
Opcode.__repr__ = str.__repr__


def process(opcode: Opcode, reg: list[int], a: int, b: int) -> int:
    match opcode:
        case "addr":
            return reg[a] + reg[b]
        case "addi":
            return reg[a] + b
        case "mulr":
            return reg[a] * reg[b]
        case "muli":
            return reg[a] * b
        case "banr":
            return reg[a] & reg[b]
        case "bani":
            return reg[a] & b
        case "borr":
            return reg[a] | reg[b]
        case "bori":
            return reg[a] | b
        case "setr":
            return reg[a]
        case "seti":
            return a
        case "gtir":
            return 1 if a > reg[b] else 0
        case "gtri":
            return 1 if reg[a] > b else 0
        case "gtrr":
            return 1 if reg[a] > reg[b] else 0
        case "eqir":
            return 1 if a == reg[b] else 0
        case "eqri":
            return 1 if reg[a] == b else 0
        case "eqrr":
            return 1 if reg[a] == reg[b] else 0
        case _:
            raise ValueError(f"Unknown opcode: {opcode}")


def test_all(opcode: int, a: int, b: int, c: int, reg: list[int], out: tuple[int, int, int, int]) -> set[Opcode]:
    candidates: set[Opcode] = set({})
    for op in Opcode:
        result = list(reg)
        result[c] = process(op, reg, a, b)
        if result == list(out):
            candidates.add(op)
    return candidates


def prob_1(data: list[str]) -> int:
    samples = list(parse(data))
    return len([s for s in samples if len(test_all(*s)) >= 3])


def prob_2(data: list[str]) -> int:
    samples = list(parse(data))
    candidates: dict[int, set[Opcode]] = defaultdict(set)
    for s in samples:
        opset = test_all(*s)
        candidates[s[0]] = opset if not candidates[s[0]] else candidates[s[0]] & opset

    seen: set[str] = set()
    while resolved := {next(iter(s)) for s in candidates.values() if len(s) == 1} - seen:
        seen |= resolved
        for s in candidates.values():
            if len(s) > 1:
                s -= resolved

    opmap = {i: next(iter(opset)) for i, opset in candidates.items()}
    program = [tuple(map(int, line.split())) for line in "\n".join(data).split("\n\n\n")[-1].strip().split("\n")]

    regs = [0, 0, 0, 0]
    for opcode, a, b, c in program:
        regs[c] = process(opmap[opcode], regs, a, b)

    return regs[0]


if __name__ == "__main__":
    solve(__file__, PART, INPUT, prob_1, prob_2)
