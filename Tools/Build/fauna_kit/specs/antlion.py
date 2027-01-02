"""The AntLion: two enormous toothed sickles on a flat square head, and a fat bristled body shaped like a teardrop.

THE REAL ANIMAL (Myrmeleon larva): it digs a cone in dry sand, sits at the bottom with only the jaws showing, and flicks sand at whatever slips in. It walks backward.
THE HYPERSEA'S: N = 2, seen from above, jaws open.

PRISMS: 1 on each of three limbs, 2 on the flank = 5 a side, + 1 sting = 11.
MOTION (science): it creeps in short pulls; the jaws open slowly and shut at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 34.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -23.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

JAW = {"dir": [1, 0, 0], "amp": 1.4, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.2), design="spar", step=2.6, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 1.2), P(4.6, 1.4), P(5.8, -1.6), P(5.0, -7.0), P(2.2, -9.0), P(1.8, -11.6)], (1.3, 1.0), 1.6)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.36)[0], P(8.4, 2.6), P(12.0, 5.6), P(12.8, 9.6), P(10.0, 12.6), P(5.4, 13.6), P(9.0, 11.2), P(10.6, 8.8), P(9.6, 6.2), P(6.6, 3.8), P(4.2, 1.6)], (1.4, 1.0), 1.4, sway=JAW)
    limbs += [face, jaw]
    for j, (t, r, z) in enumerate(((0.62, 6.6, 10.0), (0.72, 6.0, 8.0), (0.82, 5.0, 6.0))):          # the teeth inside each sickle
        limbs.append(rib(f"Tooth{k}_{j}", f"Jaw{k}", [K.along(jaw, t)[0], P(r, z)], (1.6, 0.3), 1.2, sway=JAW))
    side = rib(f"Side{k}", "Core", [P(0.6, -11.0), P(6.0, -13.4), P(10.6, -18.0), P(11.6, -23.0), P(8.6, -29.0), P(4.0, -33.0), P(0.6, -LONG)], (1.4, 1.0), 2.0)
    limbs.append(side)
    for j, z in enumerate((-16.0, -20.0, -24.0, -28.0)):          # the creases, and a tuft at the end of each
        t = min((s / 200 for s in range(201)), key=lambda s: abs(K.along(side, s)[0][2] - z) if s > 0.15 else 99)
        q = K.along(side, t)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Crease{k}_{j}", f"Side{k}", [q, P(r * 0.5, z + 1.4), P(0.6, z + 0.6)], (0.9, 0.7), 1.9))
        for m, (dr, dz) in enumerate(((4.4, 1.6), (4.8, -0.8), (4.0, -3.0))):
            limbs.append(K.grown(f"Tuft{k}_{j}_{m}", f"Side{k}", [q, P(r + 0.5 * dr, z + 0.4 * dz), P(r + dr, z + dz)], girth=(0.6, 0.15), design="spar", section=2, step=2.0))
    for j, (t, knee, foot, sw) in enumerate(((0.10, (12.0, -7.0), (18.0, -2.0), FORE), (0.20, (16.0, -13.6), (22.0, -11.0), HIND), (0.34, (18.0, -22.0), (22.6, -28.6), FORE))):          # six short limbs
        q = K.along(side, t)[0]
        leg = rib(f"Limb{k}_{j}", f"Side{k}", [q, P(0.5 * (math.hypot(q[0], q[1]) + knee[0]), 0.5 * (q[2] + knee[1]) + 0.8), P(*knee), P(*foot)], (1.6, 0.5), 2.2, sway=sw)
        limbs.append(leg)
        prisms += K.plates(leg, (0.40,), (0.5, 1.4, 3.0))
    prisms += K.plates(side, (0.42, 0.64), (0.6, 1.8, 3.6))
membranes += [K.web("Face0", "Face1", 4), K.web("Side0", "Side1", 6)]
prisms.append(K.sting(tail, -LONG - 22.6, 5.0))
SKIN = ["Side{k}", "Face{k}", "Jaw{k}"] + [f"Tooth{{k}}_{j}" for j in range(3)] + [f"Crease{{k}}_{j}" for j in range(4)] + [f"Tuft{{k}}_{j}_{m}" for j in range(4) for m in range(3)]

K.stout_all(["Limb#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the sand is moving, and you are on it.", grow=[("stream", "Limb{k}_2", 0.97, (0.6, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the pit has a bottom, and the bottom has teeth.", grow=[("blade", "Side{k}", 0.55, (1.0, 0.0, -0.3), 9.0)], thorns=["Limb{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "three years in one hole.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a circle in the dust, and nobody home.", grow=[("thread", "Limb{k}_1", 0.97, (1.0, 0.0, -0.4), 24.0)]),
}


SPEC = {
    "species": "AntLion",
    "premise": "Two enormous toothed sickles on a flat square head, and a fat bristled teardrop of a body.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ant lion larva (Myrmeleon)", "kept": ["the toothed sickles", "the square flat head", "the bristled teardrop body", "six short limbs"],
              "changed": ["no up: two faces the same", "a sting behind the teardrop"], "vessel": "no hull is a pair of jaws with a cushion"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Still, still, still, then shut: creep in close and let the jaws do it."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
