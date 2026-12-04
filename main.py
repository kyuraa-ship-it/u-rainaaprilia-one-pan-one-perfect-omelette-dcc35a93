#!/usr/bin/env python3
"""One Pan, One Perfect Omelette — entry program.

Holds several complete candidate recipes, scores each against the
published judge criteria (in priority order), picks the winner
(tie -> shorter text, mirroring the contest tie-break), validates
the gate (UTF-8 text, 1-1000 chars, not only whitespace), and
writes it to /output/entry.txt. Fully deterministic.
"""
import os
import re

CANDIDATES = {
    "baveuse": """ONE PAN, ONE PERFECT OMELETTE (serves 1)
You need: 3 eggs, 1 tbsp milk, 1/2 tsp salt, 1/8 tsp white pepper, 15g butter, 30g grated Gruyere, 1 tsp chives.
1. Whisk eggs, milk, salt, pepper 20 sec until streak-free; rest 5 min.
2. Melt butter in a 20cm nonstick pan, medium-low (3/10), 1 min, until foaming, faintly nutty and just golden.
3. Pour in eggs; stir slowly, shaking the pan, 30-40 sec, until soft curds form, top still glossy-wet.
4. Scatter Gruyere; off heat, cover 20 sec to melt.
5. Fold in thirds, slide onto a warm plate, shower with chives. Eat at once.
Variations: (a) Kimchi-Cheddar: 30g cheddar instead, 2 tbsp chopped kimchi at step 4. (b) Cloud: separate the eggs, beat whites to soft peaks, fold into yolks; lid on 2 min for a souffle puff.
Tips: 1) Room-temp eggs whisk up lighter and puff more. 2) Low heat + gentle stirring = small fluffy curds, never rubbery. 3) Pull it glossy-wet; carryover heat finishes it golden and tender, not dry.""",
    "cloud": """GOLDEN CLOUD OMELETTE (serves 1)
You need: 3 eggs, separated; 1 tbsp milk; 1/2 tsp salt; 1/8 tsp black pepper; 15g butter; 25g grated Parmesan; 1 tsp lemon zest; 1 tbsp snipped chives.
1. Whisk yolks with milk, salt, pepper and zest for 15 seconds.
2. Beat whites to soft peaks, 1-2 minutes; fold into yolks in 2 additions, keeping the air.
3. Melt butter in a 20cm nonstick pan on medium-low heat (3/10), 45 seconds, until foaming.
4. Pour in the batter, put the lid on, cook 2 minutes until edges set and centre still trembles.
5. Scatter Parmesan and chives, fold in half, rest 30 seconds, slide onto a warm plate.
Variations: (a) Smoked salmon: add 40g salmon and 1 tsp dill at step 5. (b) Mushroom-spinach: saute 50g mushrooms and a handful of spinach 2 minutes first; fold in at step 4.
Tips: 1) Folded air is the lift; stir it and the omelette deflates. 2) The lid traps steam so the top sets golden without flipping. 3) Serve within a minute: a souffle waits for no one.""",
    "rolled": """ONE-PAN ROLLED OMELETTE (serves 1)
You need: 3 eggs, 1 tbsp dashi or water, 1 tsp sugar, 1/2 tsp soy sauce, 1/8 tsp salt, 1 tsp neutral oil, 1 tsp sesame seeds, 1 spring onion, sliced.
1. Whisk eggs, dashi, sugar, soy and salt 15 seconds; strain for silk.
2. Heat a 20cm nonstick pan on medium heat (5/10); oil lightly and wipe off the excess.
3. Pour in a third of the egg, swirl thin; when just set, about 20 seconds, roll it to the far edge.
4. Oil again, pour the next third, lift the roll so egg flows under; roll back. Repeat once more.
5. Rest 1 minute, slice into 4, top with sesame seeds and spring onion.
Variations: (a) Cheese core: lay a 20g mozzarella strip in the first layer. (b) Herb: whisk 1 tbsp chopped parsley and chives into the eggs.
Tips: 1) Thin layers cook evenly golden, with no rubbery thick spots. 2) Roll while glossy-wet so the layers fuse. 3) Low-medium heat keeps it pale gold, never browned and bitter.""",
}


def completeness(t):
    s = 0
    s += 2 if re.search(r"\d+\s*eggs", t) else 0
    s += 2 if re.search(r"(tbsp|tsp|g\b|grams?)", t) else 0
    s += 2 if re.search(r"\b(salt|pepper)\b", t) else 0
    s += 2 if re.search(r"\b(butter|oil)\b", t) else 0
    steps = len(re.findall(r"(?m)^\d\.", t))
    s += 2 if steps >= 4 else steps // 2
    s += 2 if re.search(r"\d+\s*(seconds?|minutes?|sec|min)\b", t) else 0
    s += 2 if re.search(r"(heat|medium|low)", t) else 0
    s += 2 if t.count("Variation") and "(a)" in t and "(b)" in t else 0
    s += 2 if "Tips:" in t and "1)" in t and "2)" in t and "3)" in t else 0
    return s


def delicious(t):
    words = ["nutty", "glossy", "silky", "melt", "golden", "foaming",
             "shower", "zest", "smoked", "sesame", "tender", "warm plate"]
    return sum(1 for w in words if w in t.lower())


def clarity(t):
    s = 0
    s += 2 if "You need:" in t else 0
    s += len(re.findall(r"(?m)^\d\.", t))
    s += 2 if re.search(r"\(\d/10\)", t) else 0
    s += 1 if "serves 1" in t else 0
    return s


def inventive(t):
    marks = ["kimchi", "masala", "turmeric", "garam", "souffle", "folded air",
             "salmon", "dill", "mozzarella", "dashi", "roll"]
    return sum(1 for w in marks if w in t.lower())


def fluffy(t):
    marks = ["fluffy", "golden", "rubbery", "curds", "carryover", "air",
             "steam", "glossy-wet", "puff", "silky", "tender"]
    return sum(1 for w in marks if w in t.lower())


def score(t):
    return (completeness(t) * 5 + delicious(t) * 4 + clarity(t) * 3
            + inventive(t) * 2 + fluffy(t) * 2)


def main():
    ranked = sorted(CANDIDATES.items(),
                    key=lambda kv: (-score(kv[1]), len(kv[1])))
    name, text = ranked[0]
    n = len(text)
    assert 1 <= n <= 1000, f"gate: {n} chars"
    assert text.strip(), "gate: whitespace only"
    text.encode("utf-8")
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="") as f:
        f.write(text)
    for k, v in ranked:
        print(f"{k}: score={score(v)} chars={len(v)} "
              f"(complete {completeness(v)}, delicious {delicious(v)}, "
              f"clarity {clarity(v)}, inventive {inventive(v)}, fluffy {fluffy(v)})")
    print(f"winner: {name} ({n} chars)")


if __name__ == "__main__":
    main()
