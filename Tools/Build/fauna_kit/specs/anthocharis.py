"""The Anthocharis: two orange tips, tail to tail.

THE REAL ANIMAL (Anthocharis cardamines): the first butterfly of the year that has not spent the winter in somebody's shed. The male is plain white with the ends of the wings dipped in orange, and he flies up and down the same hedge all of one fine day in April looking for a female, who has no orange at all and can hide by shutting her wings and being a flower head. She lays one egg on each plant. If there are two, the first one out eats the other.

THE HYPERSEA'S: N = 2. Two broad-winged butterflies seen from above, tails to the heart, facing out, plain open wings, the whole outer half of each front wing solid, one solid spot in from it, a thin solid body and knobbed feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): up the hedge. Down the hedge.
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
    P = K.domed(a, -20.0, 5.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, c + 13.0), P(7.0, c + 25.0), P(13.0, c + 34.0), P(24.0, c + 38.0), P(36.0, c + 35.0), P(42.0, c + 28.0), P(46.0, c + 37.0), P(56.0, c + 46.0), P(68.0, c + 53.0), P(78.0, c + 52.0), P(82.0, c + 43.0), P(76.0, c + 24.0), P(64.0, c + 7.0), P(70.0, c + 5.0), P(77.0, c + 4.6), P(81.0, c)], (2.6, 1.8), 5.0)          # the edge of both wings, then the head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, c - 13.0), P(7.0, c - 25.0), P(13.0, c - 34.0), P(24.0, c - 38.0), P(36.0, c - 35.0), P(42.0, c - 28.0), P(46.0, c - 37.0), P(56.0, c - 46.0), P(68.0, c - 53.0), P(78.0, c - 52.0), P(82.0, c - 43.0), P(76.0, c - 24.0), P(64.0, c - 7.0), P(70.0, c - 5.0), P(77.0, c - 4.6), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # the other side
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    a = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.02)[0]] + [P(r, c + w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)          # a solid furred body
    b = rib(f"CoreIn{k}", f"Hind{k}", [K.along(low, 0.02)[0]] + [P(r, c - w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 5))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        edge = rib(f"Case{k}_{i}", f"{name}{k}", [K.along(side, t)[0] for t in (0.50, 0.555, 0.61, 0.665, 0.70)], (1.2, 1.2), 9.0, normal=out)          # the dipped half of the front wing, solid
        inner = rib(f"CaseIn{k}_{i}", f"{name}{k}", [K.along(side, 0.485)[0], P(56.0, c + s * 38.0), P(63.0, c + s * 34.0), P(71.0, c + s * 32.0), K.along(side, 0.735)[0]], (1.2, 1.2), 9.0, normal=out)
        limbs += [edge, inner]
        membranes.append(K.web(edge, inner, 5))
        stem = rib(f"Lamp{k}_{i}", f"{name}{k}", [K.along(side, 0.81)[0], P(66.0, c + s * 17.0)] + [P(62.0 + 3.0 * math.cos(q * math.pi / 2), c + s * (22.0 + 3.0 * math.sin(q * math.pi / 2))) for q in range(5)], (1.6, 1.6), 3.0, normal=out)          # one spot, on a vein
        limbs.append(stem)
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [K.along(side, 0.40)[0], P(40.0, c + s * 16.0), P(50.0, c + s * 6.0)], (1.2, 1.2), 9.0, normal=out))          # the front edge of the hind wing
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.975)[0], P(90.0, c + s * 9.0), P(101.0, c + s * 17.0), P(105.0, c + s * 20.0)], (1.2, 2.6), 6.0, normal=out, sway=WAG))          # a feeler with a knob on the end
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Core{k}", 3, every=2.6))          # each wing to the body, so the notch between the wings stays open
    membranes.append(K.web(f"CoreIn{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Core{k}", "CoreIn{k}"] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn", "Lamp", "Vein") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "up the hedge.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "down the hedge.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "one egg on each plant.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the first fine day.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Anthocharis",
    "premise": "Two orange tips, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Orange tip butterflies (Anthocharis cardamines)", "kept": ["two broad-winged butterflies from above, tails to the heart, facing out", "the whole outer half of each front wing solid, plain open wings behind", "one spot in from the solid tip, knobbed feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Up the hedge. Down the hedge."},
}
