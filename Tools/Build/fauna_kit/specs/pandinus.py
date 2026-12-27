"""The Pandinus: two emperor scorpions, tail to tail.

THE REAL ANIMAL (Pandinus imperator): the biggest gentleman in the family, as long as a hand and as black as a piano. The rule with scorpions is to look at the claws: small claws mean a bad sting, and this one has enormous claws. It cracks its supper with them and hardly ever troubles to sting. Under ultraviolet light it glows blue-green, and nobody is sure whom that is for. The mother carries her white young on her back.

THE HYPERSEA'S: N = 2. Two scorpions seen from above, tails to the heart, facing out: a beaded tail, a broad belly in solid rings, a square shield, four bent legs a side and two enormous solid claws held open in front.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): open the claws, slowly.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4, c + 2.6), P(9, c + 5.6), P(14, c + 3), P(19, c + 5.8), P(24, c + 3.2), P(29, c + 6), P(34, c + 3.6), P(39, c + 6.4), P(43, c + 5), P(48, c + 12), P(58, c + 15.5), P(70, c + 15.5), P(80, c + 13), P(86, c + 11), P(90, c + 5), P(91.0, c)], (2.8, 1.8), 5.0)          # one edge: a beaded tail, a broad ringed belly, a blunt shield
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4, c - 2.6), P(9, c - 5.6), P(14, c - 3), P(19, c - 5.8), P(24, c - 3.2), P(29, c - 6), P(34, c - 3.6), P(39, c - 6.4), P(43, c - 5), P(48, c - 12), P(58, c - 15.5), P(70, c - 15.5), P(80, c - 13), P(86, c - 11), P(90, c - 5), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, (t0, t1) in enumerate(((0.52, 0.58), (0.65, 0.71))):          # solid rings of the belly
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.012)[0]), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t1)[0], K.along(low, t1 + 0.012)[0]), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        arm = rib(f"Claw{k}_{i}", f"{name}{k}", [K.along(side, 0.95)[0], P(94.0, c + s * 17.0), P(100.0, c + s * 23.0), P(103.0, c + s * 36.0), P(116.0, c + s * 38.0), P(130.0, c + s * 26.0), P(137.0, c + s * 15.0)], (3.0, 1.4), 6.0, normal=out, sway=WAG)          # the outer finger of an enormous claw
        inn = rib(f"Thumb{k}_{i}", f"Claw{k}_{i}", [K.along(arm, 0.32)[0], P(107.0, c + s * 18.0), P(116.0, c + s * 17.0), P(124.0, c + s * 17.0), P(131.0, c + s * 8.0)], (2.4, 1.0), 6.0, normal=out, sway=WAG)
        x = rib(f"Mask{k}_{i}", f"Claw{k}_{i}", [K.along(arm, 0.36)[0], P(106.0, c + s * 33.0), P(116.0, c + s * 34.0), P(121.0, c + s * 27.0)], (1.2, 1.2), 6.0, normal=out)          # the palm, solid
        y = rib(f"MaskIn{k}_{i}", f"Claw{k}_{i}", [K.along(arm, 0.30)[0], P(107.0, c + s * 21.0), P(116.0, c + s * 20.0), P(121.0, c + s * 21.0)], (1.2, 1.2), 6.0, normal=out)
        limbs += [arm, inn, x, y]
        membranes.append(K.web(x, y, 3))
        for q, (t, r0, z0, dr) in enumerate(((0.68, 57.0, 17.0, -7.0), (0.74, 65.0, 17.0, -4.0), (0.80, 73.0, 17.0, -1.0), (0.86, 81.0, 16.0, 2.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(2)] + [f"{w}{{k}}_{i}" for w in ("Mask", "MaskIn") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "open the claws, slowly.", grow=[("stream", "Claw{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hardly ever stings.", grow=[("blade", "Claw{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Claw{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "as black as a piano.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "glows, for somebody.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Pandinus",
    "premise": "Two emperor scorpions, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Emperor scorpions (Pandinus imperator)", "kept": ["two scorpions from above, tails to the heart, facing out", "a beaded tail, a broad belly in solid rings, a square shield, bent legs", "two enormous solid claws held open in front"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Open the claws, slowly."},
}
