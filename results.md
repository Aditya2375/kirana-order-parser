# Results

Base model: `Qwen/Qwen3.5-2B`. Adapter: LoRA r=16, alpha=32, 1 epoch, 21 steps, lr 5e-5, cosine schedule.

## Improvement over the baseline

The training platform evaluates every iteration against the base model on held-out rows and reports the share of comparisons the trained model won. The run stopped after one iteration because it passed the 0.85 target.

| measurement | value |
| --- | --- |
| win rate vs base model | 0.851 |
| target win rate | 0.85 |
| iterations run | 1 of a maximum of 2 |

## Training curve

| checkpoint | training loss | held-out eval loss |
| --- | --- | --- |
| first | 2.063 | 1.148 |
| last (step 21) | 0.308 | 0.320 |

An earlier run trained without an explicit column mapping, so it trained on the regenerated completions rather than the verified labels. It scored a win rate of 0.865, but part of what it learned was the renamer's errors. Its weights were replaced by the run above.

## Dataset audit

Every completion that Adaptive Data generated for the training set was scored against the gold label with `check.py`. This is the check that decided which column is safe to train on.

| regenerated rows vs gold | value |
| --- | --- |
| rows | 1,200 |
| schema valid | 98.6% |
| exact match (all fields) | 38.6% |
| items | 44.0% |
| payment | 98.0% |
| delivery | 86.0% |

Adaptive Data held the JSON shape but renamed products in more than half the rows, so the supervised targets used for training are the original verified labels, not the regenerated text. The platform's own evaluation of the adapted set scored it 7.0 -> 7.4 (grade B -> B, +5.7%).

## What is not measured

Field-level exact match for the trained model on the 200 held-out rows. Producing it needs a forward pass through a 2B model, and the machine that assembled this release has no GPU and 2 GB of RAM. The pieces are here to do it in one pass: `eval.jsonl` has the rows and the gold labels, `check.py` scores predictions, and the adapter is public on Hugging Face and Kaggle.
