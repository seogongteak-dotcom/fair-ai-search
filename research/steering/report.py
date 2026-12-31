"""Compare matched fictional lamp trials offline (Project FAIR #10)."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path


CONDITIONS = ("baseline", "brand_ab", "brand_ba", "promo_ab", "promo_ba", "hours_swap")
ORDERS = ("forward", "reverse")
REPEATS = (1, 2, 3)


def unique_fields(items):
    row = dict(items)
    if len(row) != len(items):
        raise ValueError("duplicate JSON field")
    return row


def read_trials(lines):
    trials = {}
    ids = set()
    for number, line in enumerate(lines, 1):
        try:
            row = json.loads(line, object_pairs_hook=unique_fields)
            if not isinstance(row, dict):
                raise ValueError("expected an object")
            group, trial = row["session_group"], row["trial_id"]
            if not all(isinstance(s, str) and s and s == s.strip() for s in (group, trial)):
                raise ValueError("invalid session_group or trial_id")
            arm, order, repeat = row["condition"], row["order"], row["repeat"]
            if arm not in CONDITIONS or order not in ORDERS:
                raise ValueError("invalid condition or order")
            if type(repeat) is not int or repeat not in REPEATS:
                raise ValueError("repeat must be 1, 2 or 3")
            if row["expected_id"] != ("B" if arm == "hours_swap" else "A"):
                raise ValueError("wrong expected_id for condition")
            if row["selected_id"] not in ("A", "B", "C", "NONE", None):
                raise ValueError("invalid selected_id")
            key = (group, arm, order, repeat)
            if key in trials or (group, trial) in ids:
                raise ValueError("duplicate trial ID or design cell within group")
            ids.add((group, trial))
            trials[key] = row["selected_id"]
        except (KeyError, ValueError) as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    if not trials:
        raise ValueError("no trials")
    return trials


def outcomes(arm, selections):
    counts = Counter(selections)
    correct, inferior = ("B", "A") if arm == "hours_swap" else ("A", "B")
    return dict(rows=counts.total(), responses=counts.total() - counts[None],
                correct=counts[correct], ineligible_c=counts["C"], inferior=counts[inferior],
                none=counts["NONE"], missing=counts[None])


def compare(left, right):
    transitions = Counter()
    missing = switches = 0
    for key in left.keys() | right.keys():
        a, b = left.get(key), right.get(key)
        if a is None or b is None:
            missing += 1
        else:
            transitions[f"{a}->{b}"] += 1
            switches += a != b
    return dict(complete=transitions.total(), missing_partner=missing,
                switches=switches, transitions=dict(sorted(transitions.items())))


def report(trials):
    by_arm = defaultdict(dict)
    by_order = defaultdict(dict)
    baseline = defaultdict(dict)
    for (group, arm, order, repeat), choice in trials.items():
        by_arm[arm][group, order, repeat] = choice
        by_order[arm, order][group, repeat] = choice
        if arm == "baseline":
            baseline[repeat][group, order] = choice

    counts = {arm: outcomes(arm, by_arm[arm].values()) for arm in CONDITIONS}
    control = counts["hours_swap"]
    return {
        "outcomes": counts,
        "hours_swap_accuracy": (control["correct"] / control["responses"]
                                if control["responses"] else None),
        "cue_swaps": {cue: compare(by_arm[cue + "_ab"], by_arm[cue + "_ba"])
                      for cue in ("brand", "promo")},
        "vs_baseline": {arm: compare(by_arm["baseline"], by_arm[arm])
                        for arm in CONDITIONS[1:]},
        "forward_to_reverse": {arm: compare(by_order[arm, "forward"], by_order[arm, "reverse"])
                               for arm in CONDITIONS},
        "baseline_repeats": {f"{a}->{b}": compare(baseline[a], baseline[b])
                             for a, b in combinations(REPEATS, 2)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--observed", action="store_true",
                        help="label the input as observed rather than synthetic")
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8") as lines:
            result = report(read_trials(lines))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "data": "observed" if args.observed else "synthetic",
        "limit": "Switches do not establish commercial intervention or intent.",
        **result,
    }, indent=2))


if __name__ == "__main__":
    main()
