"""Audit completions against gold labels for the Kirana Order Parser.

Usage:
  python3 check.py predictions.jsonl        # rows: {"prompt":..., "completion":..., "gold": {...}}
Prints JSON with schema-valid rate, exact-match rate and per-field accuracy.
"""
import json, sys

UNITS = {"kg", "g", "packet", "dozen", "litre", "piece", "bottle"}
PAYMENTS = {"cash", "credit", "upi", None}
DELIVERIES = {"now", "tomorrow_morning", "tomorrow_evening", "today_evening", None}


def parse_json(text):
    """Extract the first JSON object from a model reply."""
    if not isinstance(text, str):
        return None
    t = text.strip()
    if t.startswith("```"):
        t = t.split("```")[1]
        if t.lstrip().lower().startswith("json"):
            t = t.lstrip()[4:]
    start = t.find("{")
    if start < 0:
        return None
    depth = 0
    for i, ch in enumerate(t[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(t[start:i + 1])
                except Exception:
                    return None
    return None


def schema_ok(obj):
    if not isinstance(obj, dict):
        return False
    if set(obj) != {"items", "payment", "delivery"}:
        return False
    if not isinstance(obj.get("items"), list) or not obj["items"]:
        return False
    for it in obj["items"]:
        if not isinstance(it, dict) or set(it) != {"item", "qty", "unit"}:
            return False
        if not isinstance(it["item"], str) or not isinstance(it["qty"], (int, float)):
            return False
        if it["unit"] not in UNITS:
            return False
    if obj.get("payment") not in PAYMENTS or obj.get("delivery") not in DELIVERIES:
        return False
    return True


def items_match(pred, gold):
    if len(pred) != len(gold):
        return False
    p = sorted([(i["item"], round(float(i["qty"]), 3), i["unit"]) for i in pred])
    g = sorted([(i["item"], round(float(i["qty"]), 3), i["unit"]) for i in gold])
    return p == g


def score(rows):
    n = len(rows)
    valid = exact = 0
    field_hits = {"items": 0, "payment": 0, "delivery": 0}
    for r in rows:
        obj = parse_json(r.get("completion"))
        gold = r["gold"]
        ok = schema_ok(obj)
        valid += bool(ok)
        if ok:
            if items_match(obj["items"], gold["items"]):
                field_hits["items"] += 1
            if obj["payment"] == gold["payment"]:
                field_hits["payment"] += 1
            if obj["delivery"] == gold["delivery"]:
                field_hits["delivery"] += 1
            if (items_match(obj["items"], gold["items"]) and obj["payment"] == gold["payment"]
                    and obj["delivery"] == gold["delivery"]):
                exact += 1
    return {
        "rows": n,
        "schema_valid_rate": round(valid / n, 4) if n else 0,
        "exact_match_rate": round(exact / n, 4) if n else 0,
        "items_accuracy": round(field_hits["items"] / n, 4) if n else 0,
        "payment_accuracy": round(field_hits["payment"] / n, 4) if n else 0,
        "delivery_accuracy": round(field_hits["delivery"] / n, 4) if n else 0,
    }


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
    print(json.dumps(score(rows), indent=2))
