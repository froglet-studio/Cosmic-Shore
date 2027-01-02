"""The Vanellus: two lapwings, back to back.

THE REAL ANIMAL (Vanellus vanellus): farmers call it peewit, for what it says, and it says it while falling out of the sky. It throws itself about over a ploughed field in spring, tumbling and turning over, and pulls out just above the furrows. If you come near the nest it drags a wing along the ground and lets you chase it. When you are far enough away the wing gets better.

THE HYPERSEA'S: N = 2. Two round plovers standing with their tails to the heart, facing out, a dark back and a broad dark band across the breast with open white below, a short bill, short legs, and one long thin crest curling up from the back of the head.

PRISMS: 4 along the breast of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): run three steps. Stop. Tip over.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(14.0, 1.0), P(28.0, 5.0), P(44.0, 9.0), P(56.0, 9.0), P(63.0, 14.0), P(67.0, 22.0), P(75.0, 27.0), P(84.0, 25.0), P(90.0, 18.0)], (2.8, 1.8), 5.0)          # a tail, a round back, a short neck, a round head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(14.0, -7.0), P(28.0, -17.0), P(44.0, -23.0), P(60.0, -20.0), P(72.0, -10.0), P(78.0, 1.0), P(80.0, 9.0), P(85.0, 13.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a round breast, a throat
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.91)[0]] + [P(82.0 + 2.0 * math.cos(q * 2 * math.pi / 6), 19.0 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Claw{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(97.0, 16.0), P(105.0, 13.6)], (3.0, 1.0), 4.0, normal=out))          # a short bill
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.84)[0], P(62.0, 24.0), P(52.0, 24.0), P(43.0, 27.0), P(35.0, 34.0)], (2.8, 0.7), 5.0, normal=out, sway=WAG))          # one long thin crest, curling up
    a = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.56, 0.42, 0.28, 0.14, 0.05)], (1.2, 1.2), 9.0, normal=out)          # a dark back, solid
    b = rib(f"Wisp{k}", f"Fore{k}", [K.along(top, 0.57)[0], P(56.0, -4.0), P(42.0, -9.0), P(26.0, -8.0), P(8.0, -3.4)], (2.4, 1.4), 6.0, normal=out)          # the edge of the folded wing
    c = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.64)[0], K.along(low, 0.58)[0]], (1.4, 1.4), 18.0, normal=out)          # a broad dark band across the breast
    d = rib(f"CaseIn{k}", f"Fore{k}", [K.along(top, 0.74)[0], K.along(low, 0.80)[0]], (1.4, 1.4), 18.0, normal=out)
    limbs += [a, b, c, d]
    membranes += [K.web(a, b, 2), K.web(c, d, 2)]
    for i, up in enumerate((1.0, -1.0)):
        shift = 5.0 * up
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.40)[0], V(45.0 + shift, 5.0 * up, -33.0), V(41.0 + shift, 6.0 * up, -42.0), V(44.0 + shift, 6.0 * up, -58.0), V(54.0 + shift, 7.0 * up, -61.0)], (2.8, 1.4), 6.0, sway=WALK))          # a short leg
        limbs.append(rib(f"Mask{k}_{i}", f"Stride{k}_{i}", [K.along(limbs[-1], 0.80)[0], V(51.0 + shift, 12.0 * up, -61.0), V(56.0 + shift, 15.0 * up, -61.0)], (1.8, 1.0), 4.0, sway=WALK))          # a toe
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "CrestIn{k}", "Case{k}", "CaseIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "tip over.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "run three steps.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a broken wing, for you.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "peewit.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Vanellus",
    "premise": "Two lapwings with long crests, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Northern lapwings (Vanellus vanellus)", "kept": ["two round plovers standing, tails to the heart, facing out", "a dark solid back and a broad band across the breast, open below", "one long thin crest curling up from the back of the head"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Run three steps. Stop. Tip over."},
}
