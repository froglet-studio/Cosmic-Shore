"""The Antennarius: two frogfish, tail to tail, fishing.

THE REAL ANIMAL (Antennarius): a fish the shape of a fist and the colour of whatever it sits on. It does not swim if it
can walk, on fins with an elbow and toes. Over its mouth it holds out a rod with something small and lively on the end.
What comes to look is gone in six thousandths of a second, which is the fastest mouth there is.

THE HYPERSEA'S: N = 2. Two round lumps of fish side on, tails to the heart, facing out: a huge mouth turned up at the
corner, a rod from the brow with a bait on it, a thick crooked spine behind that, and two fins that are feet with toes.

PRISMS: 4 along the back of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sit. Wave the bait.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
WALK = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -16.0, 34.0, 15.0, droop=0.3)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    own = {"normal": out}
    belly = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, -5.0), P(14.0, -3.0), P(24.0, 6.0), P(38.0, 11.0), P(52.0, 9.0), P(63.0, 0.0), P(70.0, -12.0), P(71.0, -20.0)], (2.4, 1.6), 4.4)
    back = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -18.0), P(13.0, -23.0), P(21.0, -34.0), P(33.0, -44.0), P(46.0, -47.0), P(57.0, -42.0), P(65.0, -33.0), P(72.0, -30.0)], (2.4, 1.6), 4.4)
    limbs += [belly, back]
    prisms += K.plates(back, (0.36, 0.48, 0.60, 0.72), (0.5, 1.9, 4.4)) + K.plates(back, (0.16,), (0.5, 1.6, 3.6))
    limbs.append(rib(f"Mouth{k}", f"Hind{k}", [near(back, P(71.0, -30.0)), P(78.0, -36.0), P(80.0, -27.0), P(75.0, -15.0), P(63.0, -5.0), P(51.0, -6.0), P(50.0, -12.0), P(60.0, -15.0), P(67.0, -23.0), near(back, P(67.0, -32.0))], (1.9, 1.6), 3.0, **own))          # the mouth, turned up at the lip and down at the corner
    limbs.append(rib(f"Rod{k}", f"Hind{k}", [near(back, P(61.0, -38.0)), P(65.0, -52.0), P(74.0, -63.0), P(86.0, -65.0), P(94.0, -58.0)], (1.4, 0.8), 3.4, sway=WAG, **own))
    limbs.append(rib(f"Bait{k}", f"Rod{k}", [P(94.0, -58.0), P(101.0, -59.0), P(104.0, -53.0), P(99.0, -51.0), P(100.0, -45.0), P(94.0, -44.0), P(91.0, -51.0), P(94.0, -58.0)], (1.2, 1.0), 2.4, sway=WAG, **own))
    limbs.append(rib(f"Horn{k}", f"Hind{k}", [near(back, P(48.0, -47.0)), P(47.0, -56.0), P(52.0, -65.0), P(58.0, -66.0), P(57.0, -57.0), near(back, P(56.0, -43.0))], (1.6, 1.4), 3.0, **own))          # the thick spine behind the rod
    limbs.append(rib(f"Sail{k}", f"Hind{k}", [near(back, P(20.0, -31.0)), P(14.0, -36.0), P(19.0, -41.0), P(21.0, -49.0), P(28.0, -50.0), P(33.0, -56.0), P(38.0, -53.0), near(back, P(42.0, -47.0))], (1.6, 1.4), 3.0, **own))          # the ragged fin along the back
    limbs.append(rib(f"Stride{k}_0", f"Fore{k}", [near(belly, P(27.0, 6.0)), P(20.0, 14.0), P(12.0, 20.0), P(10.0, 27.0), P(17.0, 25.0), P(19.0, 31.0), P(25.0, 26.0), P(29.0, 31.0), P(33.0, 24.0), P(36.0, 18.0), near(belly, P(41.0, 11.0))], (1.8, 1.6), 3.4, sway=WALK, **own))          # a fin with an elbow and toes
    limbs.append(rib(f"Stride{k}_1", f"Fore{k}", [near(belly, P(53.0, 8.6)), P(54.0, 17.0), P(50.0, 24.0), P(54.0, 28.0), P(58.0, 23.0), P(62.0, 28.0), P(66.0, 24.0), P(63.0, 15.0), near(belly, P(61.0, 2.0))], (1.8, 1.6), 3.4, sway=WALK, **own))
    fan = rib(f"Fan{k}", f"Hind{k}", [near(back, P(9.0, -19.0)), P(3.6, -26.0), P(2.4, -33.0), P(9.0, -33.0), P(13.0, -27.0), near(back, P(14.0, -20.0))], (1.4, 1.2), 3.0, **own)
    limbs.append(fan)
    ring = [P(58.0 + 3.6 * math.cos(t * math.pi / 4), -32.0 + 3.6 * math.sin(t * math.pi / 4)) for t in range(9)]
    limbs.append(rib(f"Lamp{k}", f"Hind{k}", [near(back, ring[7])] + ring[7:] + ring[1:8], (1.4, 1.4), 2.0, **own))
    for j, (r, z, w) in enumerate(((30.0, -30.0, 3.6), (42.0, -34.0, 3.0), (28.0, -14.0, 3.0), (42.0, -20.0, 3.8), (38.0, -4.0, 3.2))):          # blotches, like the sponge it sits on
        spot = [P(r + w * math.cos(t * math.pi / 3), z + w * math.sin(t * math.pi / 3)) for t in range(7)]
        limbs.append(rib(f"Spot{k}_{j}", f"Hind{k}" if j < 2 else f"Fore{k}", [near(back if j < 2 else belly, spot[4 if j < 2 else 1])] + spot[4 if j < 2 else 1:] + spot[1:(5 if j < 2 else 2)], (1.0, 1.0), 3.0, **own))
for k in range(N):
    for outline in (f"Mouth{k}", f"Bait{k}", f"Horn{k}", f"Sail{k}", f"Stride{k}_0", f"Stride{k}_1", f"Fan{k}"):
        K.fill(outline, limbs, membranes, prisms, every=3.4)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=3.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Rod{k}", "Bait{k}", "Horn{k}", "Sail{k}", "Fan{k}", "Mouth{k}", "Stride{k}_1"] + [f"Spot{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "six thousandths of a second.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "the mouth, open.", grow=[("blade", "Hind{k}", 0.30, (0.3, 0.0, -1.0), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a sponge. Certainly a sponge.", grow=[("prop", "Hind{k}", 0.40, (0.2, 0.0, -1.0), 5.0)]),
    "Space": K.form(limbs, N, "walks to the next rock.", grow=[("thread", "Fore{k}", 0.50, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Antennarius",
    "premise": "Two frogfish side on, each holding out its rod. It is for letting them come to you.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Antennarius (frogfish)", "kept": ["a lump of a body", "a huge mouth turned up at the corner", "a rod with a bait", "fins that are feet with toes"],
              "changed": ["two of them, tail to tail", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "It would rather walk."},
}
