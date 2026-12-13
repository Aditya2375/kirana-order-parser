"""Build the Kirana Order Parser corpus.

Each row: a messy shopkeeper order message (Hinglish / Devanagari / mixed)
paired with a strict JSON gold label computed from the catalog below.
Labels are deterministic: no model writes them.
"""
import json, random, argparse, os

CATALOG = [
    # canonical, aliases (roman), aliases (devanagari), units
    ("sugar", ["chini", "cheeni", "sugar", "shakkar"], ["चीनी", "शक्कर"], ["kg", "g"]),
    ("wheat_flour", ["atta", "aata", "wheat flour"], ["आटा"], ["kg"]),
    ("rice", ["rice", "chawal", "basmati"], ["चावल", "बासमती"], ["kg"]),
    ("toor_dal", ["toor dal", "arhar dal", "dal", "toor"], ["तूर दाल", "अरहर दाल", "दाल"], ["kg", "g"]),
    ("moong_dal", ["moong dal", "moong"], ["मूंग दाल"], ["kg", "g"]),
    ("chana_dal", ["chana dal", "chana"], ["चना दाल"], ["kg", "g"]),
    ("besan", ["besan", "gram flour"], ["बेसन"], ["kg", "g"]),
    ("sooji", ["sooji", "rava", "suji"], ["सूजी", "रवा"], ["kg", "g"]),
    ("poha", ["poha", "pauwa"], ["पोहा"], ["kg", "packet"]),
    ("salt", ["namak", "salt"], ["नमक"], ["kg", "packet"]),
    ("turmeric", ["haldi", "turmeric"], ["हल्दी"], ["g", "packet"]),
    ("chilli_powder", ["lal mirch", "mirch powder", "chilli powder"], ["लाल मिर्च"], ["g", "packet"]),
    ("coriander_powder", ["dhaniya powder", "coriander"], ["धनिया पाउडर"], ["g", "packet"]),
    ("garam_masala", ["garam masala"], ["गरम मसाला"], ["g", "packet"]),
    ("mustard_oil", ["sarson tel", "mustard oil", "sarson"], ["सरसों तेल"], ["litre", "bottle"]),
    ("sunflower_oil", ["refined oil", "sunflower oil", "tel"], ["रिफाइंड तेल"], ["litre", "bottle"]),
    ("ghee", ["ghee", "desi ghee"], ["घी"], ["g", "packet", "litre"]),
    ("milk", ["doodh", "milk", "taaza doodh"], ["दूध"], ["litre", "packet"]),
    ("curd", ["dahi", "curd", "yogurt"], ["दही"], ["packet", "g"]),
    ("paneer", ["paneer"], ["पनीर"], ["g", "packet"]),
    ("butter", ["butter", "makhan"], ["मक्खन", "बटर"], ["packet", "g"]),
    ("tea", ["chai patti", "chai", "tea"], ["चाय पत्ती", "चाय"], ["packet", "g"]),
    ("coffee", ["coffee"], ["कॉफी"], ["packet", "g"]),
    ("biscuit", ["biscuit", "biskut"], ["बिस्किट"], ["packet"]),
    ("parle_g", ["parle g", "parle-g", "parleg"], ["पारले जी"], ["packet"]),
    ("marie", ["marie", "marie gold"], ["मैरी"], ["packet"]),
    ("rusk", ["rusk", "toast"], ["रस्क"], ["packet"]),
    ("bread", ["bread", "double roti"], ["ब्रेड"], ["packet"]),
    ("bun", ["bun", "pav"], ["बन", "पाव"], ["packet", "piece"]),
    ("maggi", ["maggi", "noodles"], ["मैगी", "नूडल्स"], ["packet"]),
    ("chips", ["chips", "kurkure", "wafer"], ["चिप्स", "कुरकुरे"], ["packet"]),
    ("namkeen", ["namkeen", "bhujia", "mixture"], ["नमकीन", "भुजिया"], ["packet", "g"]),
    ("cold_drink", ["cold drink", "thanda", "coke", "pepsi"], ["कोल्ड ड्रिंक", "ठंडा"], ["bottle", "piece"]),
    ("water_bottle", ["water bottle", "paani", "bisleri"], ["पानी", "बोतल"], ["bottle", "piece"]),
    ("onion", ["pyaz", "onion", "kanda"], ["प्याज"], ["kg"]),
    ("potato", ["aalu", "aloo", "potato"], ["आलू"], ["kg"]),
    ("tomato", ["tamatar", "tomato"], ["टमाटर"], ["kg"]),
    ("ginger", ["adrak", "ginger"], ["अदरक"], ["g", "kg"]),
    ("garlic", ["lehsun", "garlic"], ["लहसुन"], ["g", "kg"]),
    ("green_chilli", ["hari mirch", "green chilli"], ["हरी मिर्च"], ["g"]),
    ("coriander_leaf", ["dhaniya patta", "coriander leaves", "kothimbir"], ["धनिया पत्ता"], ["g"]),
    ("lemon", ["nimbu", "lemon"], ["नींबू"], ["piece", "dozen"]),
    ("banana", ["kela", "banana"], ["केला"], ["dozen", "piece"]),
    ("apple", ["seb", "apple"], ["सेब"], ["kg", "piece"]),
    ("egg", ["ande", "egg", "eggs"], ["अंडे"], ["dozen", "piece"]),
    ("detergent", ["surf", "detergent", "washing powder"], ["सर्फ", "डिटर्जेंट"], ["packet", "kg"]),
    ("dish_bar", ["vim bar", "dish bar", "bartan sabun"], ["बर्तन साबुन"], ["piece", "packet"]),
    ("soap", ["sabun", "soap", "lifebuoy"], ["साबुन"], ["piece"]),
    ("shampoo", ["shampoo", "sampoo"], ["शैम्पू"], ["bottle", "packet"]),
    ("toothpaste", ["toothpaste", "colgate", "manjan"], ["टूथपेस्ट", "मंजन"], ["piece", "packet"]),
    ("hair_oil", ["hair oil", "tel bottle", "parachute"], ["नारियल तेल"], ["bottle", "packet"]),
    ("agarbatti", ["agarbatti", "incense"], ["अगरबत्ती"], ["packet"]),
    ("matchbox", ["matchbox", "machis"], ["माचिस"], ["packet", "piece"]),
    ("candle", ["candle", "mombatti"], ["मोमबत्ती"], ["piece", "packet"]),
    ("phenyl", ["phenyl", "floor cleaner"], ["फिनायल"], ["bottle"]),
    ("broom", ["broom", "jhadu"], ["झाड़ू"], ["piece"]),
    ("bucket", ["bucket", "balti"], ["बाल्टी"], ["piece"]),
    ("mug", ["mug", "loti"], ["मग"], ["piece"]),
    ("bindi", ["bindi", "kumkum"], ["बिंदी"], ["packet"]),
]

NUM_WORDS = {
    "ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5,
    "chhah": 6, "che": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10, "barah": 12,
    "aadha": 0.5, "adha": 0.5, "dedh": 1.5, "dhai": 2.5, "dhaai": 2.5,
    "paav": 0.25, "pao": 0.25, "pauna": 0.75, "savva": 1.25,
}
DEV_DIGITS = {"०": "0", "१": "1", "२": "2", "३": "3", "४": "4", "५": "5", "६": "6", "७": "7", "८": "8", "९": "9"}
DEV_NUM_WORDS = {
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "छह": 6, "सात": 7,
    "आठ": 8, "नौ": 9, "दस": 10, "बारह": 12, "आधा": 0.5, "डेढ़": 1.5, "ढाई": 2.5,
    "पाव": 0.25, "पौना": 0.75, "सवा": 1.25,
}

UNIT_CANON = {
    "kg": "kg", "kilo": "kg", "kilos": "kg", "किलो": "kg", "केजी": "kg",
    "g": "g", "gram": "g", "grams": "g", "gm": "g", "gms": "g", "ग्राम": "g",
    "packet": "packet", "pkt": "packet", "packets": "packet", "पैकेट": "packet",
    "dozen": "dozen", "darjan": "dozen", "दर्जन": "dozen",
    "litre": "litre", "liter": "litre", "ltr": "litre", "लीटर": "litre",
    "piece": "piece", "pieces": "piece", "nag": "piece", "पीस": "piece",
    "bottle": "bottle", "botal": "bottle", "bottles": "bottle", "बोतल": "bottle",
}

PAY = [
    ("cash", ["cash", "nakad", "nakad me", "नकद", "cash me"]),
    ("credit", ["udhaar", "udhar", "khate me", "khata", "udhaar pe", "उधार", "उधार में", "udhaari"]),
    ("upi", ["upi", "gpay", "phonepe", "online", "scan kar dunga", "यूपीआई"]),
]
DELIVERY = [
    ("now", ["abhi", "turant", "jaldi", "अभी", "तुरंत"]),
    ("tomorrow_morning", ["kal subah", "kal savere", "कल सुबह", "tomorrow morning"]),
    ("tomorrow_evening", ["kal shaam", "कल शाम", "tomorrow evening"]),
    ("today_evening", ["aaj shaam", "shaam ko", "आज शाम", "शाम को"]),
]

OPENERS = ["bhaiya", "bhaiya ji", "bhai sahab", "hello", "namaste", "sir", "bhai", ""]
CLOSERS = ["bhej dena", "bhej do", "de dena", "pack kar dena", "ghar pe bhej dena", "jaldi bhejna", "देना", "भेज देना"]


def fmt_num(v, style):
    """Render a quantity the way a shopkeeper would type it."""
    if style == "digit":
        return str(int(v)) if float(v).is_integer() else str(v)
    if style == "devdigit":
        s = str(int(v)) if float(v).is_integer() else str(v)
        return "".join(DEV_DIGITS.get(c, c) for c in s)
    if style == "word":
        rev = {1: "ek", 2: "do", 3: "teen", 4: "char", 5: "paanch", 6: "chhah",
               7: "saat", 8: "aath", 9: "nau", 10: "das", 12: "barah",
               0.5: "aadha", 1.5: "dedh", 2.5: "dhai", 0.25: "paav", 0.75: "pauna", 1.25: "savva"}
        return rev.get(v, str(v))
    rev = {1: "एक", 2: "दो", 3: "तीन", 4: "चार", 5: "पांच", 6: "छह", 7: "सात",
           8: "आठ", 9: "नौ", 10: "दस", 12: "बारह", 0.5: "आधा", 1.5: "डेढ़",
           2.5: "ढाई", 0.25: "पाव", 0.75: "पौना", 1.25: "सवा"}
    return rev.get(v, str(v))


def pick_qty(rng, unit):
    if unit == "g":
        return rng.choice([100, 200, 250, 500, 500, 250])
    if unit == "kg":
        return rng.choice([0.25, 0.5, 0.5, 1, 1, 1.5, 2, 2, 2.5, 3, 5])
    if unit == "dozen":
        return rng.choice([1, 1, 2, 0.5])
    if unit == "litre":
        return rng.choice([0.5, 1, 1, 2, 5])
    return rng.choice([1, 1, 2, 2, 3, 4, 6, 10])


def make_item(rng, style, script):
    canon, roman, dev, units = rng.choice(CATALOG)
    unit = rng.choice(units)
    qty = pick_qty(rng, unit)
    name = rng.choice(dev) if script == "dev" else rng.choice(roman)
    unit_word = rng.choice([u for u, c in UNIT_CANON.items() if c == unit])
    n = fmt_num(qty, style)
    order = rng.random()
    if order < 0.55:
        phrase = f"{n} {unit_word} {name}"
    elif order < 0.8:
        phrase = f"{name} {n} {unit_word}"
    else:
        phrase = f"{n} {name}"
        if unit in ("packet", "piece", "bottle"):
            unit_word = unit
        else:
            phrase = f"{n} {unit_word} {name}"
    return {"item": canon, "qty": float(qty), "unit": unit}, phrase


def make_message(rng):
    script = rng.choices(["roman", "dev", "mixed"], weights=[0.62, 0.2, 0.18])[0]
    style = {"roman": rng.choices(["digit", "word"], weights=[0.65, 0.35])[0],
             "dev": rng.choices(["devdigit", "word"], weights=[0.5, 0.5])[0],
             "mixed": rng.choices(["digit", "word", "devdigit"], weights=[0.6, 0.25, 0.15])[0]}[script]
    items, phrases = [], []
    for _ in range(rng.choices([1, 2, 3, 4], weights=[0.3, 0.38, 0.22, 0.1])[0]):
        it, ph = make_item(rng, style, script if script != "mixed" else rng.choice(["roman", "dev"]))
        if any(i["item"] == it["item"] for i in items):
            continue
        items.append(it)
        phrases.append(ph)
    if not items:
        it, ph = make_item(rng, style, "roman")
        items, phrases = [it], [ph]

    joiner = rng.choice([", ", ", ", " aur ", " और ", ", "])
    body = joiner.join(phrases)
    pay = rng.random()
    if pay < 0.35:
        payment = rng.choice(PAY)[0]
        pay_phrase = rng.choice([p for c, ws in PAY if c == payment for p in ws])
    else:
        payment, pay_phrase = None, ""
    dl = rng.random()
    if dl < 0.45:
        delivery = rng.choice(DELIVERY)[0]
        dl_phrase = rng.choice([p for c, ws in DELIVERY if c == delivery for p in ws])
    else:
        delivery, dl_phrase = None, ""

    parts = [rng.choice(OPENERS), body]
    if dl_phrase:
        parts.append(dl_phrase)
    parts.append(rng.choice(CLOSERS))
    if pay_phrase:
        parts.append(rng.choice(["", "paisa ", "payment "]) + pay_phrase)
    msg = " ".join(p for p in parts if p).strip()
    msg = msg.replace("  ", " ")
    if rng.random() < 0.18:
        msg = msg.capitalize() if rng.random() < 0.5 else msg
    if rng.random() < 0.12:
        msg = msg + rng.choice([" plz", " please", " जल्दी", "!!", " ok"])

    gold = {"items": items, "payment": payment, "delivery": delivery}
    return msg, gold


SYSTEM = ("You convert a kirana shop order message into JSON. Reply with JSON only, no prose. "
          'Schema: {"items":[{"item":string,"qty":number,"unit":string}],"payment":"cash"|"credit"|"upi"|null,'
          '"delivery":"now"|"tomorrow_morning"|"tomorrow_evening"|"today_evening"|null}. '
          'item is the canonical English product name; unit is one of kg, g, packet, dozen, litre, piece, bottle. '
          'Use null when the message does not say.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1200)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="/downloads/kirana-orders/data/train.jsonl")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    seen = set()
    rows = []
    while len(rows) < a.n:
        msg, gold = make_message(rng)
        if msg in seen:
            continue
        seen.add(msg)
        rows.append({"messages": [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": msg},
                                  {"role": "assistant", "content": json.dumps(gold, ensure_ascii=False, separators=(",", ":"))}],
                     "prompt": msg,
                     "completion": json.dumps(gold, ensure_ascii=False, separators=(",", ":")),
                     "gold": gold})
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", len(rows), "rows to", a.out)


if __name__ == "__main__":
    main()
