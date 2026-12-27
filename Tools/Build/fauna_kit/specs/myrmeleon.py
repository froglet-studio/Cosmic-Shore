"""The Myrmeleon: an antlion, a pair of jaws at the bottom of a hole.

THE REAL ANIMAL (Myrmeleon formicarius, the young one): it walks backwards in a circle in dry sand, flicking with its head, until it has dug a cone with sides as steep as sand will stand. Then it buries itself at the point and opens its jaws. An ant puts a foot over the edge. The sand slides. If the ant climbs, it throws sand at it. It has no other opening: it saves up everything it does not need for three years, and gets rid of it once, on the day it grows wings.
THE HYPERSEA'S: N = 2. Two long curved jaws with three teeth on the inside of each, a small square flat face, a thin neck, a fat oval body in rings with bristles in tufts down both edges, and three short legs a side.

PRISMS: 4 down each edge (8) + 1 on each hind leg (2) + 1 sting = 11.
MOTION (science): it does nothing, for days. Then the jaws are shut.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 116.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -76.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
SNAP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.1, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    jaw = rib(f"Jaw{k}", None, [P(1.8, 38.4), P(9.0, 39.0), P(19.0, 45.0), P(23.0, 55.0), P(18.0, 66.0), P(7.0, 72.0)], (5.0, 1.4), 3.0, sway=SNAP)          # a long curved jaw
    limbs.append(jaw)
    for i, (x, r0, z0) in enumerate(((0.46, 11.0, 50.0), (0.62, 12.0, 56.0), (0.78, 9.0, 62.0))):          # three teeth on the inside
        limbs.append(rib(f"Fang{k}_{i}", f"Jaw{k}", [K.along(jaw, x)[0], P(r0, z0)], (2.8, 0.5), 3.4))
    face = rib(f"Face{k}", None, [P(1.8, 38.4), P(12.0, 37.0), P(14.0, 30.0), P(11.0, 20.0), P(5.0, 14.0), P(4.4, 8.0)], (2.8, 2.2), 3.2)          # a small square face
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(15.6, 33.0, 1.8, 2.2, 8)], (1.7, 1.7), 1.6))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.98)[0], P(14.0, 3.0), P(22.0, -8.0), P(30.0, -24.0), P(31.0, -40.0), P(24.0, -57.0), P(12.0, -69.0), P(0.8, -74.0)], (3.0, 2.4), 4.0)          # fat
    limbs.append(side)
    prisms += K.plates(side, (0.30, 0.45, 0.60, 0.76), (0.5, 2.1, 4.6))
    for i, x in enumerate((0.22, 0.37, 0.52, 0.68, 0.84)):          # bristles in tufts
        e = K.along(side, x)[0]
        r0, z0 = K.rz(e)
        for j, dz in enumerate((1.0, -5.0)):
            limbs.append(rib(f"Hair{k}_{i}{j}", f"Side{k}", [e, K.polar(r0 + 8.4 - j, a, z0 + dz - i)], (1.6, 0.4), 6.0))
    for i, x in enumerate((0.30, 0.45, 0.60, 0.76)):          # in rings
        e = K.along(side, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [e] + [[r0 * math.cos(t) * math.cos(a) - 0.5 * r0 * math.sin(t) * math.sin(a), r0 * math.cos(t) * math.sin(a) + 0.5 * r0 * math.sin(t) * math.cos(a), z0 - 4.0 * math.sin(t)] for t in (0.6, 1.2, 1.94, 2.54, math.pi)], (2.6, 2.6), 6.0))
    for i, (x, pts) in enumerate(((0.10, ((26.0, 10.0), (37.0, 18.0), (43.0, 28.0))), (0.16, ((32.0, -2.0), (45.0, 0.0), (55.0, -4.0))), (0.34, ((44.0, -36.0), (53.0, -50.0), (53.0, -66.0))))):
        sw = dict(RUN, phase=math.pi * ((i + k) % 2))
        leg = rib(f"Stride{k}_{i}", f"Side{k}", [K.along(side, x)[0]] + [K.lifted(r, a, z - S, -0.12 * r) for r, z in pts], (3.0, 1.0), 4.4, sway=sw)
        limbs.append(leg)
        if i == 2:
            prisms += K.plates(leg, (0.50,), (0.5, 1.7, 3.6))
membranes += [K.web("Face0", "Face1", 2), K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Hair{{k}}_{i}{j}" for i in range(5) for j in range(2)] + [f"Band{{k}}_{i}" for i in range(4)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "nothing, for days. Then shut.", grow=[("stream", "Jaw{k}", 0.9, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "the sand is moving. It was not doing that before.", grow=[("blade", "Stride{k}_1", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Jaw{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "three years, and it has thrown nothing away.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it dug this. You are standing on the edge.", grow=[("thread", "Side{k}", 0.6, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Myrmeleon",
    "premise": "A pair of jaws at the bottom of a hole.",
    "role": "predator",
    "symmetry": N,
    "lead": 33.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Antlion larva (Myrmeleon formicarius)", "kept": ["two long curved jaws with teeth on the inside", "a small square face on a thin neck", "a fat ringed body with tufts of bristle"],
              "changed": ["it has come up out of the sand", "a sting at the far end from the jaws"], "vessel": "no hull digs its own trap"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Nothing. Nothing. Then shut."},
}
