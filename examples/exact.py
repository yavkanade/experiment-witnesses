"""Verify two explicit converters and decision problems in rational arithmetic."""
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
def product(a, b):
    return [
        [sum(u * v for u, v in zip(row, col, strict=True)) for col in zip(*b, strict=True)]
        for row in a
    ]
def value(channel, payoff):
    return sum(max(row) for row in product(list(zip(*channel, strict=True)), payoff)) / len(channel)
def certificate(source, target, converter, rewards):
    if any(sum(row) != 1 or min(row) < 0 for row in converter) or any(
        min(row) < 0 or max(row) > 1 for row in rewards
    ):
        raise ValueError("Invalid certificate")
    simulated = product(source, converter)
    upper = max(
        sum(abs(x - y) for x, y in zip(a, b, strict=True)) / 2
        for a, b in zip(simulated, target, strict=True)
    )
    lower = value(target, rewards) - value(source, rewards)
    if lower != upper:
        raise ValueError("Bounds do not match")
    return lower
def matrices():
    data = json.loads(
        Path(__file__).with_name("pairwise.json").read_text(), parse_float=F, parse_int=F
    )
    return data["P"], data["Q"]
def verify_pairs():
    p, q = matrices()
    def kernel(mapping, size):
        return [[int(col == choice) for col in range(size)] for choice in mapping]
    verified = 0
    for i, j in combinations(range(3), 2):
        k = 3 - i - j
        forward = [k] * 4
        reverse = [3] * 3
        forward[i], forward[j] = j, i
        reverse[i], reverse[j] = j, i
        for source, target, rule in ((p, q, forward), (q, p, reverse)):
            actual = product([source[i], source[j]], kernel(rule, len(target[0])))
            if actual != [target[i], target[j]]:
                raise ValueError(f"Failed conversion on states {i},{j}")
            verified += 1
    return verified
def verify():
    p, q = matrices()
    forward = q + [[F(1, 3)] * 3]
    reverse = [[v / 2 for v in row] + [F(1, 2)] for row in q]
    exclude = [[2 * v for v in row] for row in q]
    guess = [[2 * v for v in row[:3]] + [F(1, 2)] for row in p]
    return certificate(p, q, forward, exclude), certificate(q, p, reverse, guess)
if __name__ == "__main__":
    print("Exact pairwise conversions", verify_pairs())
    for label, error in zip(("P to Q", "Q to P"), verify()):
        print(label, error)
