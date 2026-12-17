"""Solve a small line/parabola comparison numerically and compare with exact bounds."""
import numpy as np
from experiment_witnesses import compare
from experiment_witnesses.__main__ import render
from secants import check_prime, verify_field
def channels(q):
    check_prime(q)
    if q > 7:
        raise ValueError("Use verify_field(q) for a larger field")
    x, y = np.divmod(np.arange(q * q), q)
    def graph(c):
        intercept = (y[:, None] - c * x[:, None] ** 2 - x[:, None] * x[None, :]) % q
        return (intercept == y[None, :]).astype(float) / q
    return graph(0), graph(1)
if __name__ == "__main__":
    report = compare(*channels(3), pairs=True)
    print(render(report))
    exact = verify_field(3)["error"]
    if any(abs(report[key]["error"] - float(exact)) > 1e-8 for key in ("p_to_q", "q_to_p")):
        raise ArithmeticError("Numerical and exact answers differ")
    print("Exact directed error in each direction", exact)
