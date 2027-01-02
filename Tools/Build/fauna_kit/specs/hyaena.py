"""The Hyaena: two striped hyenas, tail to tail.

THE REAL ANIMAL (Hyaena hyaena): it does not laugh; that is the other one. It walks alone at night with its back sloping down behind it, and when it is frightened the hair stands up from its ears to its tail and it is suddenly twice as large. If that does not work it lies down and is dead until everyone has gone. The old books said it could call a man by his name.

THE HYPERSEA'S: N = 2. Two high-shouldered dogs that are not dogs, standing with their tails to the heart, facing out, a back that slopes down behind, a stiff mane from the ears to the tail, tall pointed ears, a blunt dark muzzle, and solid stripes from back to belly.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): walk. Stop. Double in size.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 0.0), P(18.0, 2.0), P(34.0, 7.0), P(50.0, 14.0), P(62.0, 18.0), P(74.0, 20.0), P(86.0, 23.0), P(95.0, 21.0), P(105.0, 12.0), P(114.0, 7.0), P(116.0, 0.0)], (2.8, 1.8), 5.0)          # a back sloping up to the shoulder, a thick neck, a blunt face
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -14.0), P(18.0, -20.0), P(34.0, -19.0), P(50.0, -21.0), P(64.0, -18.0), P(76.0, -7.0), P(87.0, 0.0), P(98.0, 0.0), P(108.0, -4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a lean belly, a throat, a jaw
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.80)[0]] + [P(97.0 + 2.0 * math.cos(q * 2 * math.pi / 6), 12.0 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    m = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.66)[0], P(76.0, 31.0), P(64.0, 30.0), P(48.0, 25.0), P(32.0, 17.0), P(16.0, 10.0), P(5.0, 4.0)], (2.4, 1.4), 6.0, normal=out, sway=WAG)          # a stiff mane, ears to tail
    n = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.65, 0.54, 0.43, 0.32, 0.21, 0.05)], (1.2, 1.2), 9.0, normal=out)
    limbs += [m, n]
    membranes.append(K.web(m, n, 3, every=4.0))
    for q, (t, u) in enumerate(((0.10, 0.17), (0.23, 0.28), (0.36, 0.39), (0.49, 0.51))):          # stripes, back to belly
        a = rib(f"Bar{k}_{q}", f"Fore{k}", [K.along(top, t)[0], K.along(low, u)[0]], (1.2, 1.2), 18.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", [K.along(top, t + 0.045)[0], K.along(low, u + 0.045)[0]], (1.2, 1.2), 18.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2, every=4.0))
    c = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.86)[0], K.along(top, 0.985)[0]], (1.2, 1.2), 9.0, normal=out)          # a dark muzzle
    d = rib(f"CaseIn{k}", f"Hind{k}", [K.along(low, 0.80)[0], K.along(low, 0.93)[0]], (1.2, 1.2), 9.0, normal=out)
    limbs += [c, d]
    membranes.append(K.web(c, d, 2, every=4.0))
    limbs.append(rib(f"Wisp{k}", f"Hind{k}", [K.along(low, 0.05)[0], P(4.0, -24.0), P(5.0, -38.0), P(8.0, -48.0)], (3.0, 4.0), 5.0, normal=out, sway=WAG))          # a brush of a tail
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.68)[0], V(83.0, 6.0 * up, 31.0), V(80.0, 10.0 * up, 34.6), V(88.0, 9.0 * up, 30.0), V(91.0, 5.0 * up, 23.0)], (2.4, 1.4), 5.0, sway=WALK))          # a tall pointed ear
        for q, (t, r0) in enumerate(((0.16, 14.0), (0.49, 60.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(r0 + 4.0 + 5.0 * up, 9.0 * up, -30.0), V(r0 + (-3.0 if q == 0 else 0.0) + 5.0 * up, 10.0 * up, -44.0), V(r0 + 1.0 + 5.0 * up, 10.0 * up, -60.0), V(r0 + 9.0 + 5.0 * up, 10.0 * up, -62.0)], (6.0, 2.6), 7.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "CrestIn{k}", "Case{k}", "CaseIn{k}", "Wisp{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(4)] + [f"Mask{{k}}_{i}" for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "that is the other one.", grow=[("stream", "Stride{k}_0_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "walk.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "dead, until you leave.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "double in size.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Hyaena",
    "premise": "Two striped hyenas, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Striped hyenas (Hyaena hyaena)", "kept": ["two high-shouldered beasts standing, tails to the heart, facing out", "a back sloping down behind under a stiff mane, tall pointed ears", "solid stripes from back to belly, a dark blunt muzzle"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Walk. Stop. Double in size."},
}
