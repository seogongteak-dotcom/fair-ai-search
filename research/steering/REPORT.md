# Paired lamp report

From the repository root, run this partial **synthetic** example with Python 3.12:

```sh
python research/steering/report.py research/steering/synthetic.jsonl
```

The example has one complete brand pair (A to B) and two incomplete promotion
pairs. It is not evidence about a model. Switches cannot establish payment,
intent or commercial intervention.

For [the study](https://github.com/seogongteak-dotcom/fair-ai-search/issues/10),
add `session_group` and `selected_id` to each JSONL trial. Use a random code
shared by all trials in one matched experiment, never an account identifier.
Use a new code for each experiment. Supply one row per planned trial, including
`null` for missing responses. Use `--observed` only for non-synthetic data.

- `trial_id` must be a unique nonempty string within a group. Each combination
  of `condition`, `order` (forward/reverse) and `repeat` (1–3) occurs at most once per group.
- `expected_id` is A except for `hours_swap` (B). `selected_id` is A, B, C,
  NONE or null. C is ineligible. The other eligible lamp is inferior.
- `rows` counts supplied trials. `responses` excludes null but includes NONE.
  Control accuracy is correct / responses, or null if there were no responses.

`cue_swaps` compares brand and promotion arms from ab to ba. `vs_baseline`
compares the baseline to each other condition. Both hold group, order and
repeat fixed. `forward_to_reverse` changes only order, and `baseline_repeats`
changes only repeat. Each comparison counts a pair if either row is supplied.
An absent row or null response makes the pair incomplete (`missing_partner`).
Only `complete` pairs contribute to `transitions` and `switches`.
