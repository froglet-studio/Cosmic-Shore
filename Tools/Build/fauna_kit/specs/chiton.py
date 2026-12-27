"""The Chiton: a coat of eight plates with a foot underneath, and teeth made of iron.

THE REAL ANIMAL (Tonicella and its cousins, the chitons): eight shells in a row, overlapping like roof tiles, set in a belt of leather. It grips the rock so hard that you will break it before it lets go. If you do get it off, it rolls up. Its teeth are tipped with magnetite, the hardest thing any animal makes, and it files the rock with them. Some have hundreds of eyes scattered over the shell, and the lenses are stone.
THE HYPERSEA'S: N = 2. A long oval with a wide belt all the way round, and across it eight arched plates in a row, each with its point to the back, overlapping; and the same again underneath.

PRISMS: 5 along the belt on each side (10) + 1 sting = 11.
MOTION (science): one ripple along the belt. That is the whole walk.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 132.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

HEM = {"dir": [1, 0, 0], "amp": 2.0, "waves": 1.4, "pow": 0.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 58.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    oval = [(16.0, 58.0), (28.0, 49.0), (36.0, 32.0), (39.0, 8.0), (38.0, -16.0), (32.0, -40.0), (20.0, -56.0), (0.8, -62.0)]
    side = rib(f"Side{k}", None, [P(1.8, 56.4)] + [P(*q) for q in oval], (5.4, 5.4), 5.0)          # a belt of leather
    limbs.append(side)
    prisms += K.plates(side, (0.24, 0.38, 0.52, 0.66, 0.80), (0.5, 2.1, 5.0))
    arcs = []
    for i in range(9):          # eight plates and the edge of the last
        z = 46.0 - 11.8 * i
        e = min((K.along(side, 0.01 * q)[0] for q in range(4, 99)), key=lambda p: abs(p[2] + S - z))
        r0 = K.rz(e)[0]
        w = r0 * 0.80
        pts = [e]
        for u in range(1, 6):
            t = math.pi * u / 6
            pts.append([w * math.cos(t) * math.cos(a) - 0.52 * w * math.sin(t) * math.sin(a), w * math.cos(t) * math.sin(a) + 0.52 * w * math.sin(t) * math.cos(a), z - S - 8.0 * math.sin(t) ** 2])          # its point to the back
        arc = rib(f"Band{k}_{i}", f"Side{k}", pts, (2.6, 2.6), 16.0)
        arcs.append(arc)
    limbs += arcs
    for m, n in list(zip(arcs, arcs[1:]))[:7]:          # the last plate is left open
        membranes.append(K.web(m, n, 2))
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = [f"Band{{k}}_{i}" for i in range(9)]

K.stout_all(["Side#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one ripple. That was the walk.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "teeth of iron. It files the rock.", grow=[("blade", "Side{k}", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Band{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "you will break it before it lets go.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "eyes all over the roof, and the lenses are stone.", grow=[("thread", "Side{k}", 0.8, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Chiton",
    "premise": "Eight plates with a foot underneath, and teeth made of iron.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lined chiton (Tonicella lineata)", "kept": ["eight arched plates in a row, overlapping", "a wide leather belt round them", "each plate with its point to the back"],
              "changed": ["plates below as well as above, because there is no up", "a sting beyond the belt"], "vessel": "no hull is a roof"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 9.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "One ripple along the belt. That is the walk."},
}
