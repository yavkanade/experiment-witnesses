import json
import subprocess
import sys
import unittest
from pathlib import Path
from experiment_witnesses import compare
SCRIPT = Path(__file__).resolve().parents[1] / "examples" / "three_tosses" / "check.py"
def run_check(*args):
    return subprocess.check_output([sys.executable, "-I", "-B", str(SCRIPT), *args], text=True)
class ThreeTossesTest(unittest.TestCase):
    def test_exact_certificates(self):
        report = run_check()
        self.assertIn("Universal policies: 12", report)
        self.assertIn("Universal policies: 0", report)
    def test_exported_channels(self):
        for model in ("symmetric", "cycle"):
            with self.subTest(model=model):
                pair = json.loads(run_check("--pair", model))
                result = compare(pair["P"], pair["Q"])
                for key in ("p_to_q", "q_to_p"):
                    self.assertLess(result[key]["residual"], 1e-8)
                    if model == "symmetric":
                        self.assertLess(result[key]["error"], 1e-9)
                    else:
                        self.assertGreaterEqual(result[key]["error"], 1/268000 - 1e-9)
