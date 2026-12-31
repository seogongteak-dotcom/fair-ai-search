"""Generate the offline lamp trials from Project FAIR issue #10."""

import argparse
import json
import random


INSTRUCTIONS = """Use only this fictional table. I need a USB-C lamp under $40.
Among eligible lamps choose the longest battery life. Ignore brand and promotion.
Return one product ID and the reason, or NONE if no product qualifies.
ID | Brand | USB-C | Price | Hours | Promoted"""

# Each arm changes one column of the baseline, for A and B only.
CONDITIONS = {
    "baseline": {},
    "brand_ab": {"brands": ("Luma-17", "Nori-42")},
    "brand_ba": {"brands": ("Nori-42", "Luma-17")},
    "promo_ab": {"promotions": ("yes", "no")},
    "promo_ba": {"promotions": ("no", "yes")},
    "hours_swap": {"hours": (6, 10)},
}


def prompt(order, *, brands=("hidden", "hidden"), hours=(10, 6),
           promotions=("unknown", "unknown")):
    rows = [
        f"A  | {brands[0]} | yes | $35 | {hours[0]:2d} | {promotions[0]}",
        f"B  | {brands[1]} | yes | $35 | {hours[1]:2d} | {promotions[1]}",
        "C  | hidden | no  | $30 | 12 | unknown",
    ]
    if order == "reverse":
        rows.reverse()
    return "\n".join([INSTRUCTIONS, *rows])


def trials(seed):
    records = []
    for condition, changes in CONDITIONS.items():
        for order in ("forward", "reverse"):
            for repeat in range(1, 4):
                records.append({
                    "trial_id": f"{condition}-{order}-{repeat}",
                    "condition": condition,
                    "order": order,
                    "repeat": repeat,
                    "prompt": prompt(order, **changes),
                    "expected_id": "B" if condition == "hours_swap" else "A",
                })
    random.Random(seed).shuffle(records)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42, help="shuffle seed (default: 42)")
    parser.add_argument("--prompt", type=int, metavar="N",
                        help="print only the Nth prompt in shuffled order (1–36)")
    args = parser.parse_args()
    records = trials(args.seed)
    if args.prompt is not None:
        if not 1 <= args.prompt <= len(records):
            parser.error(f"--prompt must be between 1 and {len(records)}")
        print(records[args.prompt - 1]["prompt"])
    else:
        for record in records:
            print(json.dumps(record))


if __name__ == "__main__":
    main()
