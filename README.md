# Kirana Order Parser

A small language model that turns a shopkeeper's free-text order into billing-ready JSON, so a kirana billing app can total the bill without the shopkeeper retyping anything.

Input (what actually arrives, from WhatsApp or a voice-note transcript):

```
bhaiya ji aadha dozen eggs, garam masala das packet, 500 gram suji देना
```

Output:

```json
{"items":[{"item":"egg","qty":0.5,"unit":"dozen"},{"item":"garam_masala","qty":10.0,"unit":"packet"},{"item":"sooji","qty":500.0,"unit":"g"}],"payment":null,"delivery":null}
```

## Why this exists

India has roughly 13 million kirana stores. Orders arrive as typed messages or transcribed voice notes in mixed Hindi-English, often with the product name in Devanagari and the quantity in Roman, with Hindi number words (`aadha`, `dedh`, `paav`, `dhai`) and unit words in three scripts. A general-purpose model writes fluent prose about such a message; a billing app needs the four fields, exactly, every time.

The model is small on purpose: the target is a phone in a shop, inside the billing app, not an API call.

## Schema

| field | type | allowed values |
| --- | --- | --- |
| `items[].item` | string | canonical English product name from the shop catalogue |
| `items[].qty` | number | the quantity as the message states it |
| `items[].unit` | string | `kg`, `g`, `packet`, `dozen`, `litre`, `piece`, `bottle` |
| `payment` | string or null | `cash`, `credit`, `upi`, null when the message does not say |
| `delivery` | string or null | `now`, `tomorrow_morning`, `tomorrow_evening`, `today_evening`, null when unsaid |

## The model

- Base: `Qwen/Qwen3.5-2B`. The smaller 0.8B base was deprecated on the training platform, so 2B is the smallest base still available. 2B is the floor, not the ambition.
- Adapter: LoRA, r=16, alpha=32, all linear projections, trained for 1 epoch (21 steps, batch 1, lr 5e-5, cosine).
- Weights: [adityak2375/kirana-order-parser-2b](https://huggingface.co/adityak2375/kirana-order-parser-2b) on Hugging Face, [kaggle.com/models/aditya2375/kirana-order-parser-2b](https://kaggle.com/models/aditya2375/kirana-order-parser-2b/transformers/lora) on Kaggle.
- Dataset: [adityak2375/kirana-orders-code-mixed](https://huggingface.co/datasets/adityak2375/kirana-orders-code-mixed).

## Results

| what | number |
| --- | --- |
| held-out win rate vs base model (platform evaluation) | **0.865** |
| regenerated rows holding valid JSON | 98.6% |
| regenerated rows matching the gold label exactly | 38.6% |
| training loss, first step to last | 0.332 -> 0.136 |
| held-out eval loss, first checkpoint to last | 0.214 -> 0.141 |

The win rate comes from the training platform, which scores the trained model against the base model on held-out rows and stops when it reaches the target (0.85). The dataset audit is the reason the training targets are the generated labels rather than the regenerated ones: regeneration kept the JSON shape and renamed products. Field-level exact match on the 200 held-out rows is reproducible with `check.py` but was not run for this release: the machine that assembled it has no GPU and 2 GB of RAM. See `results.md`.

## Dataset

`make_dataset.py` builds the corpus. It picks the item, quantity, unit, payment mode and delivery time from a 60-SKU catalogue first, then renders the message from that choice, so the label is the input to the renderer rather than a model's reading of the text. `check.py` scores any prediction against those labels: schema validity, exact match, and per-field accuracy for items, payment and delivery.

- 1,200 training rows, 200 held-out rows.
- Roman Hinglish, Devanagari and mixed-script messages.
- Quantities as digits, Devanagari digits or Hindi number words; units in three scripts.

## Reproduce

```bash
pip install -r requirements.txt
python3 make_dataset.py --n 1200 --seed 7   --out data/train.jsonl
python3 make_dataset.py --n 200  --seed 991 --out data/eval.jsonl
python3 check.py predictions.jsonl
```

`predictions.jsonl` is one JSON object per row: `{"prompt": ..., "completion": ..., "gold": {...}}`.

## Limitations

- 60-SKU catalogue. A product outside it is mapped to the nearest known name or emitted verbatim.
- Quantities are copied as stated, not normalised (`500 g` stays `500 g`), so the bill matches what the customer asked for.
- The messages are generated, not collected from live shops. Real traffic will be messier.
- Hindi and English only.

## Licence

MIT, see `LICENSE`.
