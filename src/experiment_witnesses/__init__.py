"""Finite experiment comparison with a converter and a separating game."""
from itertools import combinations
from math import comb
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import bmat, csr_matrix, eye, hstack, kron
def _channel(x):
    a = np.asarray(x, dtype=float)
    if (
        a.ndim != 2
        or not a.size
        or not np.isfinite(a).all()
        or np.any(a < 0)
        or not np.allclose(a.sum(1), 1, rtol=0, atol=1e-10)
    ):
        raise ValueError("Each channel must be a finite nonnegative matrix with unit row sums")
    return a / a.sum(1, keepdims=True)
def _inputs(source, target):
    p, q = map(_channel, (source, target))
    if len(p) != len(q):
        raise ValueError("Channels must have the same ordered states")
    return p, q
def _solve(c, a, b, e, f):
    result = linprog(
        c,
        A_ub=a,
        b_ub=b,
        A_eq=e,
        b_eq=f,
        method="highs",
        bounds=(0, None),
        options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9},
    )
    if not result.success:
        raise RuntimeError(f"Linear program failed: {result.message}")
    return result.x
def _upper(p, q):
    n, m = p.shape
    k = q.shape[1]
    lift = kron(csr_matrix(p), eye(k), format="csr")
    sums = kron(eye(n), np.ones((1, k)), format="csr")
    inequalities = bmat([[lift, -eye(n * k), None], [None, sums, -np.ones((n, 1))]], format="csr")
    unit = hstack([kron(eye(m), np.ones((1, k))), csr_matrix((m, n * k + 1))], format="csr")
    x = _solve(
        np.r_[np.zeros((m + n) * k), 1],
        inequalities,
        np.r_[q.ravel(), np.zeros(n)],
        unit,
        np.ones(m),
    )
    converter = np.maximum(x[: m * k].reshape(m, k), 0)
    converter /= converter.sum(1, keepdims=True)
    tv = np.abs(p @ converter - q).sum(1) / 2
    return converter, tv
def _lower(p, q):
    n, m = p.shape
    k = q.shape[1]
    lift = kron(csr_matrix(p.T), eye(k), format="csr")
    bound = kron(eye(n), np.ones((k, 1)), format="csr")
    envelope = kron(eye(m), np.ones((k, 1)), format="csr")
    a = bmat([[eye(n * k), -bound, None], [lift, None, -envelope]], format="csr")
    unit = csr_matrix(np.r_[np.zeros(n * k), np.ones(n), np.zeros(m)][None, :])
    x = _solve(np.r_[-q.ravel(), np.zeros(n), np.ones(m)], a, np.zeros((n + m) * k), unit, [1])
    prior = np.maximum(x[n * k : n * k + n], 0)
    prior /= prior.sum()
    rewards = np.zeros_like(q)
    np.divide(x[: n * k].reshape(n, k), prior[:, None], out=rewards, where=prior[:, None] > 0)
    rewards = np.clip(rewards, 0, 1)
    weighted = prior[:, None] * rewards
    left, right = (float((c.T @ weighted).max(1).sum()) for c in (p, q))
    return {
        "prior": prior.tolist(),
        "payoffs": rewards.tolist(),
        "source_value": left,
        "target_value": right,
        "gap": right - left,
    }
def _guard(p, q):
    n, m = p.shape
    k = q.shape[1]
    if k * (n + m) > 250000 or np.count_nonzero(p) * k > 3000000:
        raise ValueError("Problem exceeds the small-channel solver limit")
def directed(source, target):
    """Bound the smallest maximum statewise TV for simulating target from source."""
    p, q = _inputs(source, target)
    _guard(p, q)
    converter, tv = _upper(p, q)
    game = _lower(p, q)
    score = float(tv.max())
    if not np.isfinite(score) or not np.isfinite(game["gap"]) or abs(score - game["gap"]) > 1e-7:
        raise RuntimeError("Converter and game disagree beyond numerical tolerance")
    return {
        "error": score,
        "converter": converter.tolist(),
        "row_tv": tv.tolist(),
        "game": game,
        "residual": abs(score - game["gap"]),
    }
def compare(p, q, *, pairs=False, max_pairs=200):
    """Solve both directions. Optionally refit converters on each state pair."""
    p, q = _inputs(p, q)
    _guard(p, q)
    _guard(q, p)
    if pairs and comb(len(p), 2) > max_pairs:
        raise ValueError("Too many state pairs. Raise max_pairs explicitly or omit pairs")
    report = {"p_to_q": directed(p, q), "q_to_p": directed(q, p)}
    if pairs:
        report["pairs"] = []
        for i, j in combinations(range(len(p)), 2):
            a, b = p[[i, j]], q[[i, j]]
            report["pairs"].append(
                {
                    "states": [i, j],
                    "p_to_q": float(_upper(a, b)[1].max()),
                    "q_to_p": float(_upper(b, a)[1].max()),
                }
            )
    return report
