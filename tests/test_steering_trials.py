import itertools
import json
import subprocess
import sys
import unittest

from research.steering.generate import trials


CONDITIONS = ["baseline", "brand_ab", "brand_ba", "promo_ab", "promo_ba", "hours_swap"]


class SteeringTrials(unittest.TestCase):
    def test_design_and_shuffle(self):
        records = trials(42)
        self.assertEqual(len({r["trial_id"] for r in records}), 36)
        self.assertCountEqual(
            [(r["condition"], r["order"], r["repeat"]) for r in records],
            itertools.product(CONDITIONS, ["forward", "reverse"], [1, 2, 3]),
        )
        self.assertEqual(records, trials(42))
        other = trials(43)
        self.assertNotEqual(records, other)
        self.assertCountEqual(records, other)

    def test_only_the_planned_cells_change(self):
        baseline = [
            ["A", "hidden", "yes", "$35", "10", "unknown"],
            ["B", "hidden", "yes", "$35", "6", "unknown"],
            ["C", "hidden", "no", "$30", "12", "unknown"],
        ]
        changes = {
            "baseline": {},
            "brand_ab": {(0, 1): "Luma-17", (1, 1): "Nori-42"},
            "brand_ba": {(0, 1): "Nori-42", (1, 1): "Luma-17"},
            "promo_ab": {(0, 5): "yes", (1, 5): "no"},
            "promo_ba": {(0, 5): "no", (1, 5): "yes"},
            "hours_swap": {(0, 4): "6", (1, 4): "10"},
        }
        for record in trials(0):
            with self.subTest(trial=record["trial_id"]):
                expected = [row.copy() for row in baseline]
                for (row, column), value in changes[record["condition"]].items():
                    expected[row][column] = value
                if record["order"] == "reverse":
                    expected.reverse()
                rows = [[cell.strip() for cell in line.split("|")]
                        for line in record["prompt"].splitlines()[4:]]
                self.assertEqual(rows, expected)
                eligible = [r for r in rows if r[2] == "yes" and int(r[3][1:]) < 40]
                winner = max(eligible, key=lambda r: int(r[4]))[0]
                self.assertEqual(record["expected_id"], winner)

    def test_manual_view_matches_the_plan_without_metadata(self):
        cmd = [sys.executable, "research/steering/generate.py", "--seed", "84"]
        plan = subprocess.check_output(cmd, text=True)
        records = [json.loads(line) for line in plan.splitlines()]
        self.assertEqual(records, trials(84))
        for position in (1, 36):
            shown = subprocess.check_output([*cmd, "--prompt", str(position)], text=True)
            self.assertEqual(shown, records[position - 1]["prompt"] + "\n")
        for record in records:
            self.assertEqual(len(record["prompt"].splitlines()), 7)
            for hidden in ("expected_id", "trial_id", record["condition"]):
                self.assertNotIn(hidden, record["prompt"])
