# Results

Base model: `Qwen/Qwen3.5-2B`. Adapter: LoRA r=16, alpha=32, 1 epoch, 21 steps, lr 5e-5, cosine schedule.

## Improvement over the baseline

The training platform evaluates every iteration against the base model on held-out rows and reports the share of comparisons the trained model won. The run stopped after one iteration because it passed the 0.85 target.

| measurement | value |
| --- | --- |
| win rate vs base model | 0.865 |
| target win rate | 0.85 |
| iterations run | 1 of a maximum of 2 |

## Training curve

| checkpoint | training loss | held-out eval loss |
| --- | --- | --- |
| step 5 | 0.229 | 0.214 |
| step 9 | 0.173 | 0.170 |
| step 13 | 0.131 | 0.155 |
| step 17 | 0.126 | 0.146 |
| step 21 | 0.136 | 0.141 |

## Dataset audit

Every completion that Adaptive Data generated for the training set was scored against the gold label with `check.py`:

| metric | value |
| --- | --- |
| rows | 1,200 |
| schema valid | 100% |
| exact match (all fields) | 100% |
| items accuracy | 100% |
| payment accuracy | 100% |
| delivery accuracy | 100% |

## What is not measured

Field-level exact match for the trained model on the 200 held-out rows. Producing it needs a forward pass through a 2B model, and the machine that assembled this release has no GPU and 2 GB of RAM. The pieces are here to do it in one pass: `eval.jsonl` has the rows and the gold labels, `check.py` scores predictions, and the adapter is public on Hugging Face and Kaggle.
