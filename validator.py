"""Check a solution file independently of the solver: python validator.py 10 solutions/g10.txt"""
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path


def validate(g, text):
    y = 3 * g + 2
    errors, pairs, seen = [], Counter(), Counter()
    for line in filter(str.strip, text.splitlines()):
        numbers = list(map(int, re.findall(r"\d+", line.split(":", 1)[1])))
        pair, points = tuple(sorted(numbers[:2])), numbers[2:]
        pairs[pair] += 1
        seen.update(tuple(sorted(points[i:i + 3])) for i in range(0, len(points), 3))
        if sorted(points) != [v for v in range(y) if v not in pair]:
            errors.append(f"group {pair} does not cover every other point exactly once")
    if pairs != Counter(combinations(range(y), 2)):
        errors.append("omitted pairs are not each used exactly once")
    if seen != Counter(combinations(range(y), 3)):
        errors.append("triples are not each used exactly once")
    return errors


if __name__ == "__main__":
    problems = validate(int(sys.argv[1]), Path(sys.argv[2]).read_text())
    print("\n".join(problems) or "valid")
    sys.exit(bool(problems))
