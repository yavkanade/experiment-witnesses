"""Exact three-toss comparison. Python 3.11 or later. Author: Irek."""
import argparse
import json
from fractions import Fraction as F
from itertools import product
from math import prod
FACES = tuple(product("HT", repeat=3))
POLICIES = tuple(map("".join, product("AB", repeat=7)))
HEADS, OTHER = "ABBAABA", "ABBBABA"
LOW, HALF, HIGH = F(62, 125), F(1, 2), F(63, 125)
def require(ok, label):
    if not ok:
        raise ValueError(label)
def laws(model):
    v = (3, -8, 5)
    def extra(i, j):
        return int(i != j) if model == "symmetric" else 2 * int(j == (i + 1) % 3)
    return tuple(tuple(tuple(max(0, sign * v[i] * v[j]) + extra(i, j)
                             for j in range(3)) for i in range(3)) for sign in (1, -1))
def experiments(model):
    weights = laws(model)
    for w in weights:
        require(tuple(map(sum, w)) == tuple(map(sum, zip(*w))) == (26, 66, 42), "marginals")
    def mass(w, picks, faces):
        return F(sum(w[i-1][j-1] * prod(x if face == "H" else 4-x for x, face in
                 zip((i if coin == "A" else j for coin in picks), faces))
                 for i, j in product(range(1, 4), repeat=2)), 134 * 64)
    paths = {(p, t): tuple(mass(w, p, t) for w in weights)
             for p in product("AB", repeat=3) for t in FACES}
    def channel(k):
        def picks(a, b, _):
            return k[0], k[1 + (a == "T")], k[3 + 2 * (a == "T") + (b == "T")]
        rows = tuple(zip(*(paths[picks(*t), t] for t in FACES)))
        require(all(sum(row) == 1 and min(row) > 0 for row in rows), "probabilities")
        return rows
    return {k: channel(k) for k in POLICIES}
def success(channel, prior):
    return sum(max(prior * x, (1 - prior) * y) for x, y in zip(*channel))
def best(channels, prior):
    scores = {k: success(c, prior) for k, c in channels.items()}
    peak = max(scores.values())
    return {k for k, score in scores.items() if score == peak}
def converter(source, target):
    """Find a candidate by splitting mass between bracketing likelihood ratios."""
    a, b = source
    x, y = target
    rate = [u / v for u, v in zip(a, b)]
    left = list(b)
    matrix = [[F(0)] * len(y) for _ in b]
    for j in sorted(range(len(y)), key=lambda j: x[j] / y[j]):
        want, need = x[j] / y[j], y[j]
        while need:
            available = [i for i, mass in enumerate(left) if mass]
            lo = max((i for i in available if rate[i] <= want), key=rate.__getitem__)
            hi = min((i for i in available if rate[i] >= want), key=rate.__getitem__)
            if rate[lo] == rate[hi]:
                split = [(lo, F(1))]
            else:
                p = (rate[hi] - want) / (rate[hi] - rate[lo])
                split = [(lo, p), (hi, 1 - p)]
            take = min(need, *(left[i] / w for i, w in split))
            for i, w in split:
                left[i] -= w * take
                matrix[i][j] += w * take / b[i]
            need -= take
    verify(source, matrix, target)
    return matrix
def verify(source, matrix, target):
    require(len(matrix) == 8 and all(len(r) == 8 and min(r) >= 0 and sum(r) == 1 for r in matrix), "kernel")
    for row, goal in zip(source, target, strict=True):
        require(tuple(sum(x * y for x, y in zip(row, col)) for col in zip(*matrix)) == goal, "P K = Q")
def differences(channel):
    return tuple(x - y for x, y in zip(*channel))
def prefixes(row):
    return tuple(x + y for x, y in zip(row[::2], row[1::2]))
def check(symmetric, cycle):
    require(len(symmetric) == len(cycle) == 128, "number of policies")
    for k, s in symmetric.items():
        c = cycle[k]
        require(tuple(map(prefixes, s)) == tuple(map(prefixes, c)), "two-toss law")
        require(differences(s) == differences(c), "signed differences")
        converter(symmetric[HEADS], s)
    ties = best(symmetric, HALF)
    require(ties == best(cycle, HALF) and len(ties) == 12 and HEADS in ties, "equal odds")
    for k in ties:
        converter(symmetric[k], symmetric[HEADS])
    fixed = {a + b*2 + c*4 for a, b, c in product("AB", repeat=3)}
    tv = {k: sum(map(abs, differences(s))) / 2 for k, s in symmetric.items()}
    require(max(tv[k] for k in fixed) == F(1, 134) and max(tv.values()) == F(5, 536), "TV")
    low, high = best(cycle, LOW), best(cycle, HIGH)
    require(len(low) == 3 and len(high) == 6 and not low & high, "incompatible optima")
    for p, win, lose in ((LOW, HEADS, OTHER), (HIGH, OTHER, HEADS)):
        require(win in best(cycle, p), "example winner")
        require(success(cycle[win], p) - success(cycle[lose], p) == F(1, 268000), "gap")
    print("128/128 policies identical across models in two-toss laws and signed differences")
    print("Both models: best fixed TV 1/134, best adaptive TV 5/536, ratio 5/4")
    print("Symmetric: 128 forward kernels and 12 reverse kernels verified. Universal policies: 12")
    print("Cycle: 62/125 winners", *sorted(low))
    print("Cycle: 63/125 winners", *sorted(high))
    print("Cycle: no common winner. Universal policies: 0")
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--kernel", metavar="POLICY", help="exact symmetric-model converter from ABBAABA")
    flags.add_argument("--pair", choices=("symmetric", "cycle"), help="numerical JSON for experiment-witnesses")
    args = parser.parse_args()
    if args.kernel:
        if args.kernel not in POLICIES:
            parser.error("a policy is seven letters from A and B")
        s = experiments("symmetric")
        print(json.dumps(converter(s[HEADS], s[args.kernel]), default=str, indent=2))
    elif args.pair:
        channels = experiments(args.pair)
        print(json.dumps({"P": channels[HEADS], "Q": channels[OTHER]}, default=float, indent=2))
    else:
        check(experiments("symmetric"), experiments("cycle"))
if __name__ == "__main__":
    main()
