"""The Remipes: a remipede, a blind white rower from flooded caves, and the only shellfish known to be venomous.

THE REAL ANIMAL (the remipedes, Remipedia): found in 1979 in a drowned cave under the Bahamas. It has no eyes and no colour. It swims on its back, all its oars beating in a wave, and it has fangs like a spider's, hollow, with which it empties shrimp. It looks like a centipede. It is a crustacean, and the nearest living relation the insects have.
THE HYPERSEA'S: N = 2. In one plane, a small shield of a head, two pairs of forked feelers, three pairs of hooked fangs folded beside the mouth, and a long even row of flat oars, every one the same. In the other, nothing at all but the line of its back.

PRISMS: 5 on the oars of each side (10) + 1 sting = 11.
MOTION (science): a wave runs up the oars from the tail. It has never once hurried.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

OARS = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the line of its back
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(9.0, 5.0), P(10.4, 11.0), P(8.0, 18.0), P(4.0, 21.6), P(0.3, 22.0)], (2.1, 1.4), 2.2)          # the shield, and no eyes on it
    limbs.append(face)
    for j, (t, one, two) in enumerate(((0.80, (15.0, 27.0), (30.0, 25.0)), (0.62, (19.0, 21.0), (31.0, 14.0)))):          # forked feelers
        q = K.along(face, t)[0]
        stem = rib(f"Feeler{k}_{j}", f"Face{k}", [q, P(*one), P(*two)], (1.6, 0.4), 3.0, sway=dict(OARS, phase=j))
        limbs.append(stem)
        m = K.along(stem, 0.52)[0]
        limbs.append(rib(f"Fork{k}_{j}", f"Feeler{k}_{j}", [m, P(two[0] - 6.0, two[1] - 7.0)], (1.1, 0.3), 3.0, sway=dict(OARS, phase=j)))
    for j, (t, kn, tip) in enumerate(((0.40, (19.0, 8.0), (14.6, 17.0)), (0.30, (20.0, 1.0), (21.6, 9.6)))):          # hollow fangs, folded
        limbs.append(rib(f"Fang{k}_{j}", f"Face{k}", [K.along(face, t)[0], P(kn[0] - 4.0, kn[1] - 2.0), P(*kn), P(*tip)], (2.8, 0.4), 2.6))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.16)[0], P(6.4, -4.0), P(6.4, -40.0), P(5.6, -90.0), P(3.6, -124.0), P(0.8, -138.0)], (2.1, 1.3), 4.4)
    limbs.append(side)
    for j in range(13):          # the oars, every one the same
        t = 0.10 + 0.067 * j
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = 25.0 if j < 8 else 25.0 - 3.2 * (j - 7)
        w = dict(OARS, phase=0.7 * j)
        oar = rib(f"Oar{k}_{j}", f"Side{k}", [q, P(r0 + 0.5 * L, z0 - 0.10 * L), P(r0 + L, z0 - 0.36 * L)], (3.4, 1.0), 4.2, sway=w)
        limbs.append(oar)
        limbs.append(rib(f"Blade{k}_{j}", f"Oar{k}_{j}", [K.along(oar, 0.36)[0], P(r0 + 0.82 * L, z0 - 0.52 * L)], (2.4, 0.7), 4.6, sway=w))          # each forks in two
        if j in (1, 3, 6, 8, 11):
            prisms += K.plates(oar, (0.30,), (0.5, 1.7, 3.6))
    ridge = rib(f"Case{k}", None, [Q(1.8, 8.4), Q(3.0, -4.0), Q(3.0, -60.0), Q(1.2, -130.0)], (1.5, 1.0), 9.0)
    limbs.append(ridge)
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Case{k}"] + [f"Blade{{k}}_{j}" for j in range(13)] + [f"Fork{{k}}_{j}" for j in range(2)] + [f"Oar{{k}}_{j}" for j in (0, 2, 4, 5, 7, 9, 10, 12)]
FORMS = {
    "Time": K.form(limbs, N, "the wave has reached the front. The front has gone.", grow=[("stream", "Side{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "hollow, and not for show.", grow=[("blade", "Fang{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fang{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the cave has filled. So has it.", grow=[("prop", "Side{k}", 0.3, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it has never seen how long it is.", grow=[("thread", "Feeler{k}_0", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Remipes",
    "premise": "A blind white rower out of a flooded cave. The fangs are hollow.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Remipedes (Remipedia)", "kept": ["a long even row of forked oars", "hooked hollow fangs beside the mouth", "forked feelers and no eyes"],
              "changed": ["oars on both sides alike, because there is no up", "a sting at the end of the row"], "vessel": "no hull rows in the dark by choice"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Row. Row. Fold."},
}
