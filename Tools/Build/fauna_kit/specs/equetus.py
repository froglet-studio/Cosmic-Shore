"""The Equetus: two jackknife fish, tail to tail.

THE REAL ANIMAL (Equetus lanceolatus): one black stripe begins at the tip of a fin taller than the fish, comes down it, turns at the shoulder and runs out to the end of the tail, so that the eye follows the stripe and never finds the fish. It is a drum: it has a muscle for beating on its own swim bladder, and at night the reef can hear it.

THE HYPERSEA'S: N = 2. Two low wedge-shaped fish with their tails to the heart, facing out, a tall narrow fin swept back like the blade of a knife half open, and one solid stripe that runs down the fin, bends at the shoulder and goes along the side to the tail, with two short bars across the face.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): circle. Drum. Circle back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 0.0), P(30.0, 3.0), P(50.0, 7.0), P(70.0, 12.0), P(84.0, 13.0), P(98.0, 7.0), P(110.0, -3.0), P(116.0, -11.0)], (2.8, 1.8), 5.0)          # a long taper, a high shoulder, a sloping face
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -6.0), P(30.0, -10.0), P(50.0, -14.0), P(70.0, -18.0), P(84.0, -20.0), P(98.0, -19.0), P(109.0, -16.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a flat belly
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.86)[0]] + [P(100.0 + 2.6 * math.cos(q * 2 * math.pi / 7), -2.0 + 2.6 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.2, 2.2), 2.4, normal=out))
    a = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.70)[0], P(80.0, 22.0), P(72.0, 31.0), P(58.0, 34.4)], (2.4, 1.0), 6.0, normal=out, sway=WAG)          # a tall fin, swept back like a knife half open
    b = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.60)[0], P(70.0, 20.0), P(66.0, 28.0), P(57.0, 34.0)], (2.0, 1.0), 6.0, normal=out, sway=WAG)
    c = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.70)[0], P(79.0, 1.0), P(68.0, -7.0), P(48.0, -7.0), P(26.0, -5.0), P(6.0, -3.0)], (1.6, 1.4), 7.0, normal=out)          # the stripe, turning at the shoulder
    d = rib(f"CaseIn{k}", f"Fore{k}", [K.along(top, 0.60)[0], P(69.0, 4.0), P(60.0, 0.6), P(44.0, 0.0), P(26.0, -1.0), P(6.0, -1.6)], (1.6, 1.4), 7.0, normal=out)
    e = rib(f"Bar{k}", f"Fore{k}", [K.along(top, 0.775)[0], K.along(low, 0.70)[0]], (1.4, 1.4), 18.0, normal=out)          # a bar behind the eye
    f = rib(f"BarIn{k}", f"Fore{k}", [K.along(top, 0.815)[0], K.along(low, 0.755)[0]], (1.4, 1.4), 18.0, normal=out)
    limbs += [a, b, c, d, e, f]
    membranes += [K.web(a, b, 2), K.web(c, d, 2), K.web(e, f, 2)]
    limbs.append(rib(f"Wisp{k}", f"Fore{k}", [K.along(top, 0.57)[0], P(56.0, 13.0), P(40.0, 10.0), P(24.0, 7.0), K.along(top, 0.14)[0]], (2.0, 1.4), 6.0, normal=out, sway=WAG))          # a long low fin behind it
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.68)[0], V(78.0, 6.0 * up, -30.0), V(68.0, 9.0 * up, -37.0), V(70.0, 8.0 * up, -27.0), V(77.0, 4.0 * up, -20.6)], (2.4, 1.4), 5.0, sway=WALK))          # a long belly fin
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}", "Bar{k}", "BarIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "follow the stripe.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "circle back.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "drum.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "half open.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Equetus",
    "premise": "Two jackknife fish, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 35.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Jackknife fish (Equetus lanceolatus)", "kept": ["two low wedge-shaped fish, tails to the heart, facing out", "a tall narrow fin swept back like a knife half open", "one solid stripe down the fin, round the shoulder and out along the tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Circle. Drum. Circle back."},
}
