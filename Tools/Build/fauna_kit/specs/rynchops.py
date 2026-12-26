"""The Rynchops: two black skimmers, back to back.

THE REAL ANIMAL (Rynchops niger): its bill is on wrong. The lower half is a third longer than the upper, and as thin as a knife. It flies along a river at dusk with its mouth open and the lower half cutting the water like a finger trailed from a boat, and when it touches a fish it snaps shut before the bird knows. Alone among birds it has a slit for a pupil, like a cat's. The chicks hatch with a bill like anyone else's.
THE HYPERSEA'S: N = 2. Two low birds standing with their tails to the heart, facing out, long folded wings that cross over the tail, short legs, a flat black-capped head, and a great straight bill, parted, the lower half far longer than the upper.

PRISMS: 4 along the breast of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): cut the water. Cut the water. Snap.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(14.0, 2.0), P(30.0, 7.0), P(46.0, 11.0), P(58.0, 13.0), P(66.0, 19.0), P(75.0, 23.0), P(84.0, 20.0), P(90.0, 14.0)], (2.8, 1.8), 5.0)          # a tail, a long back, a short neck, a flat head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(14.0, -5.0), P(29.0, -11.0), P(45.0, -14.6), P(60.0, -12.0), P(70.0, -4.0), P(77.0, 4.0), P(84.0, 8.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a breast, a throat
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.40, 0.50, 0.60), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.16,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.90)[0]] + [P(80.0 + 1.8 * math.cos(q * 2 * math.pi / 6), 15.6 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    a = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(100.0, 13.6), P(116.0, 9.0), P(126.0, 5.0)], (3.0, 1.4), 6.0, normal=out)          # the upper half of the bill
    b = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(100.0, 9.6), P(116.0, 6.0), P(125.0, 4.0)], (2.2, 1.4), 6.0, normal=out)
    c = rib(f"Claw{k}", f"Hind{k}", [K.along(low, 0.93)[0], P(98.0, 2.6), P(118.0, -4.0), P(140.0, -11.0), P(153.0, -15.0)], (3.0, 1.4), 7.0, normal=out)          # the lower half, a third longer
    d = rib(f"ClawIn{k}", f"Hind{k}", [K.along(low, 0.87)[0], P(96.0, -3.0), P(116.0, -9.6), P(138.0, -14.8), P(152.0, -16.2)], (2.2, 1.4), 7.0, normal=out)
    limbs += [a, b, c, d]
    membranes += [K.web(a, b, 2), K.web(c, d, 2)]
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.68)[0], P(74.0, 13.0), P(84.0, 12.0)], (2.0, 1.4), 5.0, normal=out))          # the edge of the cap
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.62)[0], V(58.0, 7.0 * up, 4.0), V(48.0, 9.0 * up, -4.0), V(30.0, 7.0 * up, 0.0), V(12.0, 5.0 * up, 7.0), V(5.0, 4.0 * up, 14.0)], (3.6, 1.0), 6.0, sway=WALK))          # a long folded wing, its tip over the tail
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.48)[0], V(47.0, 6.0 * up, -24.0), V(45.0, 7.0 * up, -36.0), V(55.0, 9.0 * up, -39.0)], (2.8, 1.4), 5.0, sway=WALK))          # a short leg
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}"] + [f"{w}{{k}}_{i}" for w in ("Stride",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "snap.", grow=[("stream", "Claw{k}", 0.5, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "a slit, like a cat's.", grow=[("blade", "Stride{k}_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "cut the water.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "on wrong.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Rynchops",
    "premise": "Two black skimmers, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 25.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Black skimmers (Rynchops niger)", "kept": ["two low birds standing, tails to the heart, facing out", "long folded wings that cross over the tail, short legs", "a great straight bill, parted, the lower half far longer than the upper"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Cut the water. Cut the water. Snap."},
}
