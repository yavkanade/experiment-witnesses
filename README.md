# experiment-witnesses

[**Play the interactive experiment**](https://yavkanade.github.io/experiment-witnesses/) · [Download the offline HTML](https://raw.githubusercontent.com/yavkanade/experiment-witnesses/main/docs/index.html)

Pick a pair of shapes, then try all three. Change the task from guessing the hidden shape to ruling one out. The lab shows every possible clue, its probability and the best action. The expected scores are calculated directly from the probability tables. Practice rounds are random.

**Can one observation be converted into another without knowing the hidden state?**

Two instruments agree on every pair of possible states. With all three states in play, converting one instrument's output into the other's incurs an error of at least **1/6** in one direction and **1/4** in the other.

Give the tool two finite statistical experiments. It returns a randomized converter, its total variation error in each state and a decision problem that certifies a lower bound on the best achievable error. The smallest possible worst-state error is the directed Le Cam deficiency.

| Three-state example | P → Q | Q → P |
|---|---:|---:|
| Each pair of states, with a separate converter | 0 | 0 |
| All three states, with one converter | 1/6 | 1/4 |

[Worked notebook](examples/walkthrough.ipynb) · [Exact fraction check](examples/exact.py) · [Input matrices](examples/pairwise.json) · [52,025,100 pairs](#lines-and-parabolas)

## Can the same scores hide different information?

In [two three-toss experiments](examples/three_tosses/), every one of 128 strategies keeps its score at equal odds. In one experiment, 12 strategies can each simulate all 128. In the other, none can. This working example includes a standard-library check and inputs for the solver.

## Run it

Use Python 3.11 or later. The examples run locally.

~~~sh
git clone https://github.com/yavkanade/experiment-witnesses.git
cd experiment-witnesses
python -m pip install .
experiment-witnesses examples/pairwise.json --pairs
experiment-witnesses examples/pairwise.json --json
python examples/exact.py
python examples/curves.py
python examples/secants.py
python -m unittest discover -s tests -v
~~~

The exact checks in `examples/exact.py` and `examples/secants.py` use only the Python standard library. The first verifies all six pairwise conversions and matches the two global bounds. The second checks the [lines and parabolas example](#lines-and-parabolas) over fields of size 3 and 101.

Open [docs/index.html](docs/index.html) locally in a browser to run the lab without installing Python. With Node.js installed, run `node tests/lab.cjs` to compare the lab with [the input matrices](examples/pairwise.json) and check the best actions and expected rewards for every shape set, task and pass reward.

## Use your own experiments

Rows give states in the same order. Columns are observable outcomes, whose number can differ between experiments. The entries of each row must be finite, nonnegative and sum to one.

~~~python
from experiment_witnesses import directed
source = [[1], [1]]
target = [[1, 0], [0, 1]]
result = directed(source, target)
print(result["error"])
print(result["converter"])
print(result["game"])
~~~

With no information about a fair binary state, a converter can toss a fair coin. Its worst-case total variation error is 1/2. The game of guessing the state under a uniform prior gives the same lower bound.

## Inspect both sides

For a source channel `P` and a target `Q`, the converter `K` is row stochastic. The quantity of interest is

~~~text
δ(P → Q) = min_K max_s  ½ Σ_j |(PK)[s,j] − Q[s,j]|.
~~~

Rows of `K` correspond to source observations and columns to target observations. A single converter must work for every state. With `--pairs`, the tool also fits a separate converter on each pair of states.

The first linear program minimizes the largest row sum of positive differences. Because both rows have unit mass, this sum equals total variation. The returned converter provides an upper bound, recomputed directly from the absolute differences.

A second linear program searches for a prior and a payoff table with entries between 0 and 1. For each observation the decision maker chooses the action with the largest posterior expected payoff. Writing `W[s,a] = prior[s] × payoff[s,a]` gives

~~~text
value(C) = Σ_i max_a Σ_s C[s,i] W[s,a].
~~~

Any converter with worst-case error ε can reproduce a target decision rule within ε in expected reward. Hence `value(Q) − value(P)` is a lower bound. The software evaluates the optimal actions under both channels and checks the gap against the converter's error. A discrepancy above 10⁻⁷ raises an error.

The general solver uses floating-point arithmetic. Tiny residuals are numerical evidence. For the three-state example, `examples/exact.py` verifies matching upper and lower bounds using rational arithmetic.

## Why every pair can agree

The three-state channels appear, up to output order, in Bertschinger and Rauh, [*The Blackwell relation defines no lattice*, Example 18](https://arxiv.org/abs/1401.3146). P reveals the state half the time and otherwise returns a common symbol. Q names a uniformly chosen state that is wrong. Once a pair of possible states is announced, each channel reveals the true state half the time and gives no information otherwise. The converter can depend on the announced pair. For instance, if the possible states are A and B, turn a revealed A into an excluded B, a revealed B into an excluded A and the common symbol into an excluded C. Reverse these assignments to convert back.

For P → Q, reward correctly excluding a state. For Q → P, reward a correct guess with one point and allow a pass for half a point. The [exact calculation](examples/exact.py) uses a uniform prior in both games.

| Decision problem | Best reward with P | Best reward with Q | Advantage |
|---|---:|---:|---:|
| Exclude a wrong state | 5/6 | 1 | 1/6 for Q |
| Guess or pass | 3/4 | 1/2 | 1/4 for P |

## Lines and parabolas

A hidden point lies in the square over the prime field with `q` elements. One instrument reports a uniformly chosen nonvertical line through the point. The other reports a uniformly chosen monic parabola through it.

| At q = 101 | Result |
|---|---:|
| Possible states | 10,201 |
| Pairs of states with perfect conversion both ways | 52,025,100 |
| Best chance of naming a line through the point, given the line | 1 |
| Best chance of naming a line through the point, given the parabola | 2/101 |
| Worst-state conversion error, optimized in either direction | 99/101 |

The guessing probabilities use a uniform prior on points. The conversion errors use the worst state. The two calculations below show why the gap in the guessing game equals the optimal conversion error.

### A converter for any announced pair

Write the line as `L(X) = aX + b`. Suppose the two possible points have first coordinates `r` and `s`. Map the line to

~~~text
H(X) = L(X) + (X − r)(X − s)
     = X² + (a − r − s)X + b + rs.
~~~

This is a translation of the coefficient pair, so it is a bijection. The added term vanishes at both coordinates, even when `r = s`. The map therefore takes the uniform distribution of lines through either point to the uniform distribution of parabolas through that point. Subtraction converts back. The rule depends on the announced pair.

### Why one global converter must lose at least 99/101

Ask for any line containing the hidden point. Reporting an observed line succeeds with probability 1. Given a parabola, the uniform prior leaves its `q` points equally likely. A line can meet it at most twice, and a line through any two of those points attains two hits. The best possible success probability is `2/q`. A converter with worst-state total variation error `ε` would achieve success at least `1 − ε`, so `ε ≥ 1 − 2/q`. Asking for a monic parabola reverses the argument. Subtracting `X²` reduces interpolation through two points with distinct first coordinates to line interpolation.

### A global converter that attains the bound

Independently of the observation, draw a uniform unordered pair of **distinct** field elements `r,s`. Apply the same translation. For a true point with first coordinate `x`, the output passes through it precisely when `x` belongs to the drawn pair. That occurs with probability `(q − 1) / C(q, 2) = 2/q`.

For each successful pair, translating the uniform input slope gives a uniform output slope. The conditional output is exactly the desired distribution. All remaining mass lies outside its support. Hence the total variation error is `1 − 2/q` at every state. Subtracting the same random polynomial gives the reverse converter with the same error.

### What the code checks

- [The exact check](examples/secants.py) enumerates all 10,201 monic quadratic differences and verifies that 5,050 have two distinct roots. Each coordinate occurs in 100 of these pairs.
- It checks the translation for all 5,151 unordered pairs of first coordinates, including repetitions. Each unequal pair covers `101²` pairs of points and each equal pair covers `C(101, 2)`. This accounts for all 52,025,100 pairs without running a separate optimization for each.
- [The numerical example](examples/curves.py) solves both global directions and all 36 pairs at `q = 3`. The tests also construct both full conversion matrices at `q = 3, 5, 7` and check every row against the formula.

For a machine-checked proof and a comparison of fields with rings, see [Lines and parabolas](https://github.com/yavkanade/lines-and-parabolas).

These examples demonstrate how to verify a comparison. They make no claim of novelty or priority.

[MIT license](LICENSE). AI was heavily used in the development of this software.
