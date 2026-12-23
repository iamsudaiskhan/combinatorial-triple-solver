# Combinatorial triple solver

[![tests](https://github.com/iamsudaiskhan/combinatorial-triple-solver/actions/workflows/tests.yml/badge.svg)](https://github.com/iamsudaiskhan/combinatorial-triple-solver/actions/workflows/tests.yml)

Take the numbers 0 to y − 1, where y = 3g + 2. Split **every** possible triple into groups so that:

- each group has g triples that share no numbers, so it leaves out exactly two numbers
- every pair of numbers is left out by exactly one group
- every triple is used exactly once

For g = 10 that means placing 4,960 triples into 496 groups. A freelance client brought me this problem.

## Results

Timed on a 2-core cloud machine: one run per case, seven for g = 10. The solver handles every case from g = 1 to 10, and all ten answers pass `validator.py`, which shares no code with the solver.

| g | numbers | groups | triples | time |
|---|---|---|---|---|
| 5 | 17 | 136 | 680 | 1.5 s |
| 8 | 26 | 325 | 2,600 | 7.0 s |
| 10 | 32 | 496 | 4,960 | 10–17 s |

Each run saves its answer in `solutions/`.

## How it works

A direct model has a yes/no choice for every triple in every group, and it grows quickly. This solver uses the symmetry of the problem instead.

Put the numbers on a circle. If a group works when 0 and d are left out, rotating it gives a working group for every other pair at distance d. So the solver only needs one base group per distance: 16 groups instead of 496 for g = 10. The remaining rule is that each family of rotated triples is used once.

OR-Tools CP-SAT solves that smaller problem. When y is even, the pair at distance y/2 maps to itself halfway round, so its base group has to do the same.

## Run it

```bash
pip install -r requirements.txt
python solver.py --g 10
python validator.py 10 solutions/g10.txt
```

## Limits

The solver only looks for solutions with this rotation symmetry. If it finds none, that does not prove the problem has no solution. I have not tested beyond g = 10.
