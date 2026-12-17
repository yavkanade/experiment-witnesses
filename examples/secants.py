"""Check every coefficient difference and every pair of first coordinates exactly."""
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from math import comb, isqrt
def check_prime(q):
    if not isinstance(q, int) or q < 3 or any(q % i == 0 for i in range(2, isqrt(q) + 1)):
        raise ValueError("Use a prime integer of at least 3")
def shift(q, r, s):
    """Add these two offsets to the line coefficients to obtain the parabola."""
    return (-(r + s)) % q, (r * s) % q
def verify_field(q):
    check_prime(q)
    field = range(q)
    root_counts = Counter()
    secants = set()
    hits = [0] * q
    for u in field:
        roots = [[] for _ in field]
        for x in field:
            roots[(-x * x - u * x) % q].append(x)
        for v, points in enumerate(roots):
            root_counts[len(points)] += 1
            if len(points) == 2:
                secants.add((u, v))
                for x in points:
                    hits[x] += 1
    if root_counts != {0: comb(q, 2), 1: q, 2: comb(q, 2)}:
        raise ArithmeticError("Unexpected intersection counts")
    covered = 0
    classes = 0
    for r, s in combinations_with_replacement(field, 2):
        u, v = shift(q, r, s)
        if any((x * x + u * x + v) % q for x in (r, s)):
            raise ArithmeticError("Pair conversion failed")
        if ((u, v) in secants) != (r != s):
            raise ArithmeticError("Secant membership failed")
        covered += q * q if r != s else comb(q, 2)
        classes += 1
    if covered != comb(q * q, 2) or set(hits) != {q - 1}:
        raise ArithmeticError("Incomplete coverage")
    lower = 1 - Fraction(max(root_counts), q)
    upper = max(1 - Fraction(n, len(secants)) for n in hits)
    if lower != upper:
        raise ArithmeticError("Decision and converter bounds disagree")
    return {
        "states": q * q,
        "pairs": covered,
        "coordinate_classes": classes,
        "differences": sum(root_counts.values()),
        "secants": len(secants),
        "hits_per_coordinate": hits[0],
        "cross_success": 1 - lower,
        "error": upper,
    }
if __name__ == "__main__":
    for q in (3, 101):
        r = verify_field(q)
        print(
            f"q = {q} | {r['states']:,} states | {r['pairs']:,} state pairs covered by {r['coordinate_classes']:,} coordinate pairs"
        )
        print(
            f"{r['differences']:,} coefficient differences | {r['secants']:,} secants | {r['hits_per_coordinate']} through each coordinate"
        )
        print(f"Success 1 vs {r['cross_success']} | directed error {r['error']} both ways")
