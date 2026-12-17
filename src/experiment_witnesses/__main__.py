import argparse
import json
from pathlib import Path
from . import compare
def render(r):
    lines = []
    for key in ("p_to_q", "q_to_p"):
        a = r[key]
        lines.append(
            f"{key}  converter {a['error']:.10f}  game gap {a['game']['gap']:.10f}  residual {a['residual']:.2g}"
        )
    if "pairs" in r:
        pairs = r["pairs"]
        worst = max((max(row["p_to_q"], row["q_to_p"]) for row in pairs), default=None)
        lines.append(
            f"{len(pairs)} pairs | maximum directed error {worst:.10f}"
            if pairs
            else "No state pairs"
        )
    return "\n".join(lines)
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Find a stochastic converter and a matching decision game."
    )
    parser.add_argument("input", type=Path, help="JSON object with stochastic matrices P and Q")
    parser.add_argument(
        "--pairs", action="store_true", help="Also refit each pair of states (up to 200 pairs)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Include converters, state errors, priors and payoff tables",
    )
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        result = compare(data["P"], data["Q"], pairs=args.pairs)
    except (OSError, KeyError, TypeError, ValueError, RuntimeError, OverflowError) as e:
        parser.error(str(e))
    print(json.dumps(result, indent=2, allow_nan=False) if args.json else render(result))
if __name__ == "__main__":
    main()
