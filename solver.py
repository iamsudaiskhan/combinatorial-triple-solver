"""Partition all triples of {0..y-1}, y = 3g + 2, into groups of g disjoint triples.

Each group leaves out exactly two points, and every pair of points is left out once.

The search uses the rotation v -> v + 1 (mod y). If a group works for the omitted
pair (0, d), rotating it gives a group for every pair at distance d. So only one base
group per distance is needed, and each rotation class of triples must be used once.
That shrinks the model from y(y-1)/2 groups to y//2 base groups.
"""
import argparse
import time
from itertools import combinations
from pathlib import Path

from ortools.sat.python import cp_model


def rotate(triple, shift, y):
    return tuple(sorted((v + shift) % y for v in triple))


def rotation_class(triple, y):
    """Smallest rotation of a triple, used as the name of its class."""
    return min(rotate(triple, -v, y) for v in triple)


def solve(g, time_limit=600, workers=8, seed=0):
    y = 3 * g + 2
    half = y // 2 if y % 2 == 0 else None
    model = cp_model.CpModel()
    by_class, by_point, blocks = {}, {}, []

    for d in range(1, y // 2 + 1):
        for t in combinations([v for v in range(y) if v not in (0, d)], 3):
            block = (t,)
            if d == half:
                # Rotating by y/2 maps the pair (0, y/2) to itself, so the base
                # group must map to itself too. Pick triples together with their image.
                image = rotate(t, half, y)
                if image < t or set(image) & set(t):
                    continue
                block = (t, image)
            var = model.new_bool_var("")
            blocks.append((d, block, var))
            by_class.setdefault(rotation_class(t, y), []).append(var)
            for v in (v for tr in block for v in tr):
                by_point.setdefault((d, v), []).append(var)

    for group in (*by_class.values(), *by_point.values()):
        model.add_exactly_one(group)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = workers
    solver.parameters.random_seed = seed
    if solver.solve(model) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None

    base = {}
    for d, block, var in blocks:
        if solver.value(var):
            base.setdefault(d, []).extend(block)

    groups = {}
    for d, triples in base.items():
        for s in range(half if d == half else y):
            pair = tuple(sorted((s, (s + d) % y)))
            groups[pair] = sorted(rotate(t, s, y) for t in triples)
    return dict(sorted(groups.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--g", type=int, required=True, help="triples per group")
    p.add_argument("--time-limit", type=float, default=600, help="seconds")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--out", type=Path, help="default: solutions/g<G>.txt")
    a = p.parse_args()
    if a.g < 1:
        p.error("g must be at least 1")

    start = time.perf_counter()
    groups = solve(a.g, a.time_limit, a.workers)
    took = time.perf_counter() - start
    if groups is None:
        raise SystemExit(f"g={a.g}: no solution found in {took:.1f} s")
    out = a.out or Path("solutions") / f"g{a.g}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(
        f"Group {i} (omitted pair: {pair}): [{','.join(map(str, ts))}]\n"
        for i, (pair, ts) in enumerate(groups.items(), 1)))
    print(f"g={a.g}: {len(groups)} groups in {took:.1f} s -> {out}")


if __name__ == "__main__":
    main()
