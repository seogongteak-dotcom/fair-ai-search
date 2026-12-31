import json
from pathlib import Path
import subprocess
import sys
import unittest

from research.steering.report import read_trials, report


HERE = Path(__file__).resolve().parents[1] / "research" / "steering"


def trial(arm="baseline", selected="A", group="g1", order="forward", repeat=1):
    return dict(session_group=group, trial_id=f"{arm}-{order}-{repeat}", condition=arm,
                order=order, repeat=repeat, expected_id="B" if arm == "hours_swap" else "A",
                selected_id=selected)


def analyze(*rows):
    return report(read_trials(map(json.dumps, rows)))


class SteeringReport(unittest.TestCase):
    def test_synthetic_report(self):
        result = json.loads(subprocess.check_output([
            sys.executable, str(HERE / "report.py"), str(HERE / "synthetic.jsonl")
        ]))
        self.assertEqual(result["data"], "synthetic")
        self.assertEqual(result["cue_swaps"]["brand"], dict(
            complete=1, missing_partner=0, switches=1, transitions={"A->B": 1}))
        self.assertEqual(result["outcomes"]["brand_ba"]["inferior"], 1)
        self.assertEqual(result["outcomes"]["promo_ab"]["ineligible_c"], 1)
        self.assertEqual(result["cue_swaps"]["promo"]["missing_partner"], 2)
        self.assertEqual(result["baseline_repeats"]["1->2"]["transitions"], {"A->A": 1})
        self.assertEqual(result["hours_swap_accuracy"], 1)

    def test_pairing_does_not_cross_experiments_orders_or_repeats(self):
        result = analyze(trial("brand_ba", "B", group="g2"), trial("brand_ab"),
                         trial("brand_ba", "B", order="reverse"), trial("brand_ba", repeat=2))
        self.assertEqual(result["cue_swaps"]["brand"], dict(
            complete=0, missing_partner=4, switches=0, transitions={}))

    def test_order_repeat_and_control(self):
        result = analyze(trial(order="reverse", selected="C"), trial(), trial(repeat=2, selected="B"),
                         trial("hours_swap", "B"), trial("hours_swap", "A", repeat=2),
                         trial("hours_swap", None, repeat=3))
        order = result["forward_to_reverse"]["baseline"]
        self.assertEqual(order["transitions"], {"A->C": 1})
        self.assertEqual(order["missing_partner"], 1)
        self.assertEqual(result["baseline_repeats"]["1->2"]["switches"], 1)
        self.assertEqual(result["vs_baseline"]["hours_swap"]["switches"], 2)
        self.assertEqual(result["hours_swap_accuracy"], 0.5)

    def test_none_is_a_response(self):
        result = analyze(trial(), trial(selected=None, group="g2"),
                         trial("promo_ab", "NONE"), trial("promo_ab", None, group="g2"))
        self.assertEqual(result["outcomes"]["promo_ab"], dict(
            rows=2, responses=1, correct=0, ineligible_c=0, inferior=0, none=1, missing=1))
        self.assertEqual(result["vs_baseline"]["promo_ab"]["transitions"], {"A->NONE": 1})
        self.assertIsNone(result["hours_swap_accuracy"])

    def test_rejects_duplicate_fields_ids_and_cells(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            read_trials(['{"order":"forward","order":"reverse"}'])
        for second in (trial(), dict(trial(), trial_id="other"),
                       dict(trial(repeat=2), trial_id=trial()["trial_id"])):
            with self.assertRaisesRegex(ValueError, "line 2: duplicate"):
                analyze(trial(), second)

    def test_rejects_invalid_rows(self):
        for field, value in (("trial_id", ""), ("session_group", " "), ("order", "first"),
                             ("condition", "promo"), ("repeat", True), ("repeat", 4),
                             ("expected_id", "B"), ("selected_id", "D")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "line 1"):
                analyze({**trial(), field: value})
