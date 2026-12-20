# Can one three-toss strategy replace all the others?

**Irek** · Work in progress · Finite example

Two versions of a coin experiment give every one of the 128 strategies the same score as its counterpart when the hypotheses are equally likely. Even the first two tosses have the same distribution in both versions, under each hypothesis.

In one version, **12 strategies can each simulate all 128**. In the other, **none can**.

| Exact check | Symmetric | Cycle |
|---|---:|---:|
| Best fixed total variation | 1/134 | 1/134 |
| Best adaptive total variation | 5/536 | 5/536 |
| Ratio | 5/4 | 5/4 |
| Optimal strategies at equal odds | 12 | 12 |
| Strategies that can simulate every strategy | **12** | **0** |

This example separates a good score on one task from the ability to reproduce an observation. It extends the [three-toss example](https://github.com/yavkanade/three-tosses) with two modified pairs of laws. The Lean proofs there cover the original statements. The checks here use exact rational arithmetic in Python. The underlying coin problem comes from Shannon Morris’s [MathOverflow question](https://mathoverflow.net/questions/515367). Its asymptotic question remains outside the scope of this example.

## Run the example

From this directory, with Python 3.11 or later, run

~~~sh
python check.py
~~~

No packages, network connection, model or data download are needed. To inspect one exact converter, run `python check.py --kernel BBBBBBB`. The rows and columns follow the face order HHH, HHT, HTH, HTT, THH, THT, TTH, TTT.

## The experiment

A hidden hypothesis selects a law for the two head probabilities. Draw the two probabilities once, keep them fixed and make the tosses conditionally independent. You may choose which coin to toss after seeing the previous faces. You get three tosses.

The rows below specify the head probability of coin A and the columns that of B, both in the order 1/4, 1/2, 3/4. Add the **same** matrix N to each of the two tables on the left. Divide every entry by 134.

~~~text
       U                 V             N symmetric        N cycle
   9   0  15         0  24   0          0   1   1         0   2   0
   0  64   0        24   0  40          1   0   1         0   0   2
  15   0  25         0  40   0          1   1   0         2   0   0
~~~

All four laws have identical row and column sums, (26, 66, 42)/134. The two choices of N are a symmetric matrix and a directed cycle. They also have the same sum when weighted by the product of the two biases. These facts give identical distributions for two tosses, including when the first outcome determines which coin is tossed second.

For any fixed policy, the probability of a particular transcript is linear in the law. The added matrix cancels in the difference between hypotheses. Consequently **every signed difference at every leaf** agrees across versions. This implies equal total variation and equal optimal guessing accuracy at prior 1/2 for each policy.

## What counts as a simulation?

The seven letters of a policy name give the coin chosen at the start, after H and T, then after HH, HT, TH and TT. Thus `ABBAABA` tosses A and B, then repeats a coin that showed heads if possible, breaking ties in favor of A.

Let P be its two-by-eight table of face probabilities under the two hypotheses. A target policy has a table Q of the same shape. A simulation is a matrix K with nonnegative entries and row sums one such that

~~~text
P K = Q.
~~~

The converter may depend on the target policy. It sees only the completed transcript and must use the same rule under both hypotheses. This is an offline comparison of information. It does not prescribe how to reproduce a live interaction.

### Symmetric version

The script constructs one K from `ABBAABA` to each of the 128 policies, checking both probability rows exactly. It also verifies conversions back to `ABBAABA` from all 12 policies tied for first at equal odds. Composition gives every one of those 12 the ability to simulate every target.

Any other policy scores strictly lower at equal odds. It cannot simulate a better policy, since a successful simulation would let it copy the better guessing rule.

The construction splits probability mass between observations whose likelihood ratios bracket the desired ratio. Only the resulting matrices matter for the certificate. The example makes no claim that this procedure works on arbitrary inputs.

### Cycle version

If a policy could simulate every other policy, it would be optimal for guessing the hypothesis at every prior. For prior p on the first hypothesis and rows u, v, optimal success is

~~~text
sum over transcripts t of max(p u[t], (1 - p) v[t]).
~~~

Here are all the maximizers at two nearby priors.

| Prior | Optimal policies |
|---|---|
| 62/125 (49.6%) | `AABBBBA`, `ABBAABA`, `BAAABAA` |
| 63/125 (50.4%) | `ABBBABA`, `ABBBABB`, `BAABBAA`, `BAABBAB`, `BBAAAAA`, `BBAAAAB` |

The lists are disjoint. For a particularly close comparison, `ABBAABA` and `ABBBABA` differ only in their action after HH. The first wins at 49.6% and the second at 50.4%. Each advantage is exactly **1/268,000** in success probability. The gap is deliberately reported in absolute terms.

## Try a general solver

With [experiment-witnesses](https://github.com/yavkanade/experiment-witnesses) installed, compare those same two policies in both versions. These commands export floating-point inputs for the numerical solver.

~~~sh
python check.py --pair symmetric > symmetric.json
python check.py --pair cycle > cycle.json
experiment-witnesses symmetric.json
experiment-witnesses cycle.json
~~~

Here P follows `ABBAABA` and Q follows `ABBBABA`. These two policies agree everywhere except after HH. The [solver used for this comparison](https://github.com/yavkanade/experiment-witnesses/blob/c0f056ec026a6b3666be0481881ebcb561db5f24/src/experiment_witnesses/__init__.py) gives the following numerical errors.

| Model | P to Q | Q to P |
|---|---:|---:|
| Symmetric | 0 | 0 |
| Cycle | 0.0000037539 | 0.0000052927 |

The gap of 1/268,000 in guessing success gives a lower bound on each positive error, using a different prior for each direction. The exact check above is independent of solver tolerances.

For a different example of the same distinction, [lines and parabolas](https://github.com/yavkanade/lines-and-parabolas) asks what happens when a converter can be chosen separately for each pair of states.

AI was heavily used in the development of this example, its verification code and the exposition. No claim of priority is made.
