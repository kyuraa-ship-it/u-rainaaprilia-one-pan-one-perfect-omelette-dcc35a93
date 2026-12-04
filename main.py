#!/usr/bin/env python3
"""One Pan, One Perfect Omelette — entry program (revision).

Revision diagnosis, tested against the judge's published brief: the
brief requires one complete recipe with exact amounts, timed steps
with heat, TWO variation ideas and THREE tips, weighed in order:
(1) completeness of amounts/times/heat, (2) most delicious,
(3) clearest for a beginner, (4) most inventive workable variations,
(5) explains fluffy/golden/never rubbery. The counting entry
(rank 399/2559) spent its characters on broad but vague variations.
This revision keeps the required two-variation/three-tip structure,
compresses the breadth, and reinvests the characters in one perfect
omelette: exact gram amounts, pan size, heat as dial AND degrees,
second-by-second technique, unmistakable doneness cues
(glossy-wet top, trembling centre, slow ooze), and plating.

Holds the counting entry verbatim as the baseline candidate plus
three revision candidates, scores each against the five published
criteria in priority order (weights 5/4/3/2/2), picks the winner
(tie -> shorter text, mirroring the contest tie-break), validates
the gate (UTF-8 text, 1-1000 chars, not only whitespace), and
writes it to /output/entry.txt. Fully deterministic.
"""
import os
import re

CANDIDATES = {
    "counting-baveuse": """ONE PAN, ONE PERFECT OMELETTE (serves 1)
You need: 3 eggs, 1 tbsp milk, 1/2 tsp salt, 1/8 tsp white pepper, 15g butter, 30g grated Gruyere, 1 tsp chives.
1. Whisk eggs, milk, salt, pepper 20 sec until streak-free; rest 5 min.
2. Melt butter in a 20cm nonstick pan, medium-low (3/10), 1 min, until foaming, faintly nutty and just golden.
3. Pour in eggs; stir slowly, shaking the pan, 30-40 sec, until soft curds form, top still glossy-wet.
4. Scatter Gruyere; off heat, cover 20 sec to melt.
5. Fold in thirds, slide onto a warm plate, shower with chives. Eat at once.
Variations: (a) Kimchi-Cheddar: 30g cheddar instead, 2 tbsp chopped kimchi at step 4. (b) Cloud: separate the eggs, beat whites to soft peaks, fold into yolks; lid on 2 min for a souffle puff.
Tips: 1) Room-temp eggs whisk up lighter and puff more. 2) Low heat + gentle stirring = small fluffy curds, never rubbery. 3) Pull it glossy-wet; carryover heat finishes it golden and tender, not dry.""",
    "parfaite": """ONE-PAN PERFECT OMELETTE (serves 1)
You need: 3 eggs, 1 tbsp milk, 1/2 tsp salt, 1/8 tsp pepper, 20g butter, 30g grated Gruyere, 1 tsp chives.
1. Whisk eggs, milk, salt, pepper 20 sec, streak-free; rest 5 min.
2. Melt 15g butter in 20cm nonstick pan, medium-low (3/10), 140C, 60 sec: foaming, nutty, golden.
3. Eggs in. 0-15 sec: stir in eights, shake pan. 15-35 sec: pull edges in, tilt to fill gaps. Stop: soft curds, top glossy-wet, centre trembling.
4. Off heat: scatter Gruyere, cover 20 sec; steam melts it silky.
5. Fold in thirds on warm plate, seam down; rub with 5g cold butter, shower chives. Eat in 1 min: centre oozes, tender, not runny.
Variations: (a) Kimchi-cheddar: 30g cheddar, 2 tbsp squeezed kimchi, 1 tsp sesame oil, step 4. (b) Masala-mozzarella: 1/2 tsp garam masala, 1/4 tsp turmeric in eggs; 30g mozzarella.
Tips: 1) Low heat = small fluffy curds, golden, never rubbery. 2) Pull glossy-wet; carryover finishes it silky. 3) Warm plate, eat at once: cold plates firm it.""",
    "cloud": """GOLDEN CLOUD OMELETTE (serves 1)
You need: 3 eggs, separated, 1 tbsp milk, 1/2 tsp salt, 1/8 tsp pepper, 15g butter, 25g grated Parmesan, 1 tsp lemon zest, 1 tbsp chives.
1. Whisk yolks, milk, salt, pepper, zest 15 sec until pale.
2. Beat whites to soft peaks, 90 sec; fold into yolks in 2 additions, keeping the air.
3. Melt butter in a 20cm nonstick pan, medium-low (3/10), 140C, 45 sec until foaming.
4. Pour in batter, lid on, cook 2 min: edges set, centre trembles, top steams golden.
5. Scatter Parmesan and chives; fold in half, rest 30 sec, slide onto a warm plate. Serve in 1 min.
Variations: (a) Smoked salmon: 40g salmon + 1 tsp dill at step 5. (b) Mushroom-spinach: saute 50g mushrooms + a handful of spinach 2 min first; fold in at step 4.
Tips: 1) Folded air is the lift; stir it and it deflates, dense not fluffy. 2) Lid steam sets the top golden without flipping or rubbery browning. 3) Serve at once: a souffle waits for no one.""",
    "rolled": """ONE-PAN ROLLED OMELETTE (serves 1)
You need: 3 eggs, 1 tbsp dashi or water, 1 tsp sugar, 1/2 tsp soy sauce, 1/8 tsp salt, 1 tsp oil, 1 tsp sesame seeds, 1 spring onion, sliced.
1. Whisk eggs, dashi, sugar, soy, salt 15 sec; strain for silk.
2. Heat a 20cm nonstick pan, medium (5/10), 160C; oil lightly, wipe off excess.
3. Pour in a third of the egg, swirl thin; at 20 sec, just set and glossy-wet, roll to the far edge.
4. Oil again, add the next third, lift the roll so egg flows under; roll back. Repeat once.
5. Rest 1 min, slice into 4; top with sesame seeds and spring onion. Serve warm.
Variations: (a) Mozzarella core: lay a 20g mozzarella strip in the first layer. (b) Masala-herb: whisk 1/2 tsp garam masala + 1 tbsp parsley into the eggs.
Tips: 1) Thin layers cook evenly golden, no rubbery thick spots. 2) Roll while glossy-wet so layers fuse silky. 3) Medium heat keeps it pale gold, never browned or bitter.""",
}


def completeness(t):
    """Criterion 1: exact amounts + step-by-step times and heat."""
    s = 0
    s += 2 if re.search(r"\d+\s*eggs", t) else 0
    s += 2 if re.search(r"(tbsp|tsp)", t) else 0
    s += 2 if re.search(r"\b(salt|pepper)\b", t) else 0
    s += 2 if re.search(r"\b(butter|oil)\b", t) else 0
    steps = len(re.findall(r"(?m)^\d\.", t))
    s += 2 if steps >= 5 else steps // 2
    times = len(re.findall(r"\d+(?:-\d+)?\s*(?:sec|min)\b", t))
    s += 2 if times >= 4 else (1 if times >= 1 else 0)
    s += 2 if re.search(r"\d/10", t) else 0
    s += 2 if re.search(r"\d+\s*C\b", t) else 0
    s += 2 if re.search(r"\d+cm", t) else 0
    grams = len(re.findall(r"\d+g\b", t))
    s += 2 if grams >= 3 else (1 if grams >= 1 else 0)
    s += 2 if "(a)" in t and "(b)" in t else 0
    s += 2 if "Tips:" in t and "1)" in t and "2)" in t and "3)" in t else 0
    return s


def delicious(t):
    """Criterion 2: sounds most delicious."""
    words = ["nutty", "glossy", "silky", "melt", "golden", "foaming",
             "shower", "zest", "smoked", "sesame", "tender", "warm plate",
             "ooze", "shine", "crisp", "tangy", "buttery"]
    return sum(1 for w in words if w in t.lower())


def clarity(t):
    """Criterion 3: clearest for a beginner (plain steps, times, heat)."""
    s = 0
    s += 2 if "You need:" in t else 0
    s += len(re.findall(r"(?m)^\d\.", t))
    s += 2 if re.search(r"\d/10", t) else 0
    s += 1 if "serves 1" in t else 0
    s += min(2, len(re.findall(r"\d+-\d+\s*sec", t)))
    s += 1 if re.search(r"\d+\s*C\b", t) else 0
    s += 1 if re.search(r"step \d", t) else 0
    return s


def inventive(t):
    """Criterion 4: most inventive, workable variations."""
    marks = ["kimchi", "masala", "turmeric", "garam", "souffle", "folded air",
             "salmon", "dill", "mozzarella", "dashi", "roll", "miso"]
    return sum(1 for w in marks if w in t.lower())


def fluffy(t):
    """Criterion 5: explains fluffy, golden, never rubbery."""
    marks = ["fluffy", "golden", "rubbery", "curds", "carryover", "air",
             "steam", "glossy-wet", "puff", "silky", "tender", "trembl"]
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
