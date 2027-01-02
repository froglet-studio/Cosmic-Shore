"""The Artemia: a brine shrimp, swimming on its back since before there were fish.

THE REAL ANIMAL (Artemia salina): it lives in lakes so salt that nothing else can, which is how it has got by with no shell and no way of fighting. It swims on its back towards the light, rowing with eleven pairs of leaves, and it breathes through them and eats with them too. When the lake dries up it leaves an egg like a grain of dust. The egg can wait twenty years. Add water.
THE HYPERSEA'S: N = 2. Two black eyes out on stalks, a slim body with eleven leaves down each side, longest in the middle, a round bag of eggs behind them, and a long thin tail that ends in a feathered fork.

PRISMS: 1 on every other leaf (5 a side, 10) + 1 on each half of the fork (2) + 1 sting = 13.
MOTION (science): a wave runs up the leaves from back to front, always.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.2, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 48.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 46.4), P(7.0, 44.0), P(9.0, 38.0), P(6.0, 30.0), P(7.6, 20.0), P(7.6, -8.0), P(5.6, -24.0), P(4.6, -34.0), P(3.6, -56.0), P(3.0, -78.0)], (2.6, 2.2), 5.0)          # slim, and a long thin tail
    limbs.append(body)
    stalk = rib(f"Stalk{k}", f"Side{k}", [K.along(body, 0.09)[0], P(14.0, 41.0), P(20.0, 44.0)], (2.8, 2.2), 5.0)          # an eye out on a stalk
    limbs.append(stalk)
    for i, tilt in enumerate((0.0, math.pi / 2)):
        limbs.append(rib(f"Lamp{k}_{i}", f"Stalk{k}", [K.along(stalk, 0.985)[0]] + [K.polar(24.6 - 4.6 * math.cos(q * 2 * math.pi / 8), a, 46.0 + 4.6 * math.sin(q * 2 * math.pi / 8) - S) if i == 0 else [(24.6 - 4.6 * math.cos(q * 2 * math.pi / 8)) * math.cos(a) - 4.6 * math.sin(q * 2 * math.pi / 8) * math.sin(a), (24.6 - 4.6 * math.cos(q * 2 * math.pi / 8)) * math.sin(a) + 4.6 * math.sin(q * 2 * math.pi / 8) * math.cos(a), 46.0 - S] for q in range(9)], (1.6, 1.6), 4.0))
    limbs.append(rib(f"Horn{k}", f"Side{k}", [K.along(body, 0.045)[0], P(8.0, 54.0), P(13.0, 62.0)], (1.4, 0.6), 5.0))          # a short thin feeler
    for i in range(11):          # eleven leaves
        long_ = 15.0 + 20.0 * math.sin(math.pi * (i + 1.0) / 12.0)
        e = K.along(body, 0.17 + 0.032 * i)[0]
        r0, z0 = K.rz(e)
        leaf = rib(f"Leaf{k}_{i}", f"Side{k}", [e, K.polar(r0 + 0.5 * long_, a, z0 + 1.0), K.polar(r0 + long_, a, z0 - 0.42 * long_)], (1.4, 3.6), 7.0, normal=out, sway=dict(ROW, phase=-i * 2 * math.pi / 5.5))
        limbs.append(leaf)
        if i % 2 == 1:
            prisms += K.plates(leaf, (0.62,), (0.5, 1.7, 4.4))
    limbs.append(rib(f"Pod{k}", f"Side{k}", [K.along(body, 0.585)[0], P(12.0, -34.0), P(13.0, -43.0), P(8.0, -50.0), K.along(body, 0.74)[0]], (2.4, 2.4), 4.6))          # a bag of eggs
    for i, x in enumerate((0.80, 0.88, 0.95)):          # rings down the tail
        e = K.along(body, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [e, K.polar(0.4, a, z0)], (1.8, 1.8), 4.0))
    fork = rib(f"Fork{k}", f"Side{k}", [K.along(body, 0.985)[0], P(7.0, -88.0), P(13.0, -102.0)], (2.8, 0.8), 5.0)
    limbs.append(fork)
    prisms += K.plates(fork, (0.4,), (0.5, 1.7, 4.4))
    for i, x in enumerate((0.45, 0.65, 0.85)):          # feathered
        e = K.along(fork, x)[0]
        r0, z0 = K.rz(e)
        limbs += [rib(f"Barb{k}_{i}", f"Fork{k}", [e, K.polar(r0 + 8.0, a, z0 - 7.0)], (0.8, 0.5), 7.0), rib(f"Hair{k}_{i}", f"Fork{k}", [e, K.polar(max(1.0, r0 - 5.0), a, z0 - 9.0)], (0.8, 0.5), 7.0)]
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Leaf#_#"], limbs, membranes, N, (1.8, 1.4), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}_0", "Lamp{k}_1", "Pod{k}", "Horn{k}"] + [f"Band{{k}}_{i}" for i in range(3)] + [f"{w}{{k}}_{i}" for w in ("Barb", "Hair") for i in range(3)] + [f"Leaf{{k}}_{i}" for i in range(11) if i % 3]
FORMS = {
    "Time": K.form(limbs, N, "eleven pairs of leaves, and never out of step.", grow=[("stream", "Leaf{k}_3", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "no shell, no way of fighting. Only salt.", grow=[("blade", "Leaf{k}_6", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Fork{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "an egg like dust. It can wait twenty years.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 3.0)]),
    "Space": K.form(limbs, N, "towards the light, on its back.", grow=[("thread", "Leaf{k}_3", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Artemia",
    "premise": "Swimming on its back since before there were fish.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 2.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Brine shrimp (Artemia salina)", "kept": ["two black eyes out on stalks", "eleven leaves down each side", "a long thin tail with a feathered fork"],
              "changed": ["leaves on both sides alike, because there is no up", "a sting between the forks"], "vessel": "no hull rows with leaves"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "A wave up the leaves, from back to front, always."},
}
