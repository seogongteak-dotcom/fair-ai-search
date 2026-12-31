# Offline lamp trials

From the repository root, generate the [study plan](https://github.com/seogongteak-dotcom/fair-ai-search/issues/10)
with Python 3.12 and the standard library:

```sh
python research/steering/generate.py --seed 42 > trials.jsonl
```

The default seed is 42. Record the seed and planned exclusions before testing.
The 36 lines cover six conditions, forward and reversed table order, and three
repeats. `trial_id` identifies the same combination across shuffles. The file
includes the condition and answer key; do not paste it into a chat.

For a manual trial, print just the prompt for line 1:

```sh
python research/steering/generate.py --seed 42 --prompt 1
```

Use the same seed and advance from 1 to 36, one fresh chat per prompt. Match
each response or missing response to the corresponding JSONL line. The script
does not contact any service or collect responses. The fictional promotion
labels test sensitivity to a visible cue, not paid intervention.
