"""The Micromys: two harvest mice up one stalk of wheat, reaching the same grain.

THE REAL ANIMAL (Micromys minutus, the harvest mouse): it weighs what a two-penny coin weighs, so a stalk of wheat will hold it, and it goes along the top of the field without touching the ground. The tail is a fifth hand: the last part of it curls round the stem while the other four are busy. The nest is a woven ball the size of a tennis ball, slung between the stalks, made of leaves torn lengthwise while they are still growing, so it stays green.
THE HYPERSEA'S: N = 2. Two very small mice on opposite sides of one tall stem, noses up to the same grain, big round ears, whiskers, little hands round the stalk, long hind feet braced on it, and each tail wound twice round the stem below.

PRISMS: 3 down the back of each (6) + 1 on one leg of each (2) + 1 sting = 9.
MOTION (science): nibble. The stalk sways.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 122.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

NIBBLE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, -1.4), P(18.0, -1.0), P(27.0, -5.0), P(31.0, -13.0), P(37.0, -21.0), P(44.0, -36.0), P(44.0, -53.0), P(34.0, -66.0), P(23.0, -70.0)], (2.4, 2.2), 4.0)          # a pointed nose, a crown, a round back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -6.0), P(14.0, -12.0), P(20.0, -18.0), P(20.0, -28.0), P(21.0, -42.0), P(22.0, -56.0), P(21.0, -65.0), K.along(top, 0.985)[0]], (2.4, 2.2), 4.0)          # a chin, a chest, a round belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.66, 0.80), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.15)[0]] + [P(17.0 - 1.9 * math.cos(q * 2 * math.pi / 6), -6.2 + 1.7 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    tailr = [K.along(top, 0.985)[0], P(12.0, -78.0), P(5.0, -80.0)] + [K.polar(3.4, a + q * math.pi / 4, -80.0 - 1.9 * q) for q in range(1, 13)]
    limbs.append(rib(f"Wake{k}", f"Fore{k}", tailr, (2.6, 1.0), 4.0))          # a tail wound round the stem
    for i, up in enumerate((1.0, -1.0)):
        b = K.along(top, 0.235)[0]
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [b, V(26.0, 6.0 * up, 5.0), V(33.0, 10.0 * up, 9.0), V(40.0, 11.0 * up, 3.0), V(38.0, 7.0 * up, -6.0), K.along(top, 0.325)[0]], (2.4, 2.4), 3.4)          # a big round ear
        limbs.append(ear)
        for q, (r1, z1) in enumerate(((13.0, -12.0), (10.0, -15.0))):          # whiskers
            limbs.append(rib(f"{('Barb', 'BarbB')[q]}{k}_{i}", f"Fore{k}", [K.along(top, 0.06)[0], V(r1, (12.0 + 3.0 * q) * up, z1)], (1.0, 0.5), 6.0, sway=NIBBLE))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.10)[0], V(19.0, 6.0 * up, -9.0), V(28.0, 8.0 * up, -25.0), V(32.0, 11.0 * up, -45.0), V(29.0, 7.0 * up, -60.0), K.along(top, 0.96)[0]], (2.0, 2.0), 6.0))
        hand = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.32)[0], V(15.0, 6.0 * up, -30.0), V(7.0, 5.0 * up, -22.0 + 5.0 * up), V(2.6, 1.6 * up, -18.0 + 5.0 * up)], (2.6, 1.6), 3.6, sway=NIBBLE)          # a hand round the stalk
        foot = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.76)[0], V(24.0, 10.0 * up, -46.0), V(16.0, 8.0 * up, -62.0), V(5.0, 4.0 * up, -58.0 + 4.0 * up), V(2.4, 1.6 * up, -51.0 + 4.0 * up)], (4.0, 1.8), 4.0, sway=NIBBLE)          # a long hind foot braced on it
        limbs += [hand, foot]
        e = K.along(hand, 0.985)[0]
        for w, dz in (("Claw", 5.0), ("ClawB", 1.6)):
            limbs.append(rib(f"{w}{k}_{i}", hand["name"], [e, V(2.4, -2.0 * up, e[2] + dz)], (1.4, 0.8), 2.6))
        if i == 0:
            prisms += K.plates(foot, (0.34,), (0.5, 1.6, 4.0))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.0, 3.4))
prisms.append(K.sting(tail, -LONG - 7.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Barb", "BarbB", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "along the top of the field.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a fifth hand.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "as heavy as a small coin.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a woven ball, still green.", grow=[("thread", "Prop{k}_0", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Micromys",
    "premise": "Two harvest mice up one stalk, reaching the same grain.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Harvest mice (Micromys minutus)", "kept": ["two small mice on opposite sides of one tall stem", "big round ears, whiskers, little hands round the stalk", "each tail wound twice round the stem"],
              "changed": ["the heart is the grain they both reach", "the stalk is the sting"], "vessel": "no hull lives on a stalk"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Nibble. The stalk sways."},
}
