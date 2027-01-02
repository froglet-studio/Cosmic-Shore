"""The Caddis: a caddisfly larva, a small keen head and six legs out of the end of a tube it built from stones.

THE REAL ANIMAL (Limnephilus): it glues grit, twigs and snail shells round itself with silk, and wears the result until it can fly.
THE HYPERSEA'S: N = 2, seen from above. The tube is rings of rough stones, no two the same size, open at both ends.

PRISMS: 5 down the tube a side (10) + 1 sting = 11.
MOTION (science): the legs row, all six on one side of the beat; the tube bumps along behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -49.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 15.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 16.4), P(5.0, 20.0), P(7.0, 27.0), P(5.6, 33.0), P(2.6, 36.0), P(0.3, 36.4)], (2.0, 1.7), 1.7)          # a small hard head
    brow = rib(f"Brow{k}", f"Face{k}", [K.along(face, 0.44)[0], P(3.6, 25.4), P(0.3, 24.6)], (1.7, 1.5), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.62)[0]] + [P(*q) for q in loop(7.4, 31.0, 1.3, 1.3, 7)], (1.3, 1.3), 1.0)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.90)[0], P(3.6, 38.0), P(0.8, 39.4)], (1.6, 0.8), 1.4)
    limbs += [face, brow, lamp, jaw]
    for j in range(3):          # six legs, all crowded at the front and all reaching forward
        limbs.append(rib(f"Stride{k}_{j}", f"Face{k}", [K.along(face, 0.10 + 0.09 * j)[0], P((21.0, 18.0, 14.0)[j], (16.0, 22.0, 26.0)[j]), P((27.0, 24.4, 19.0)[j], (21.0, 28.0, 33.4)[j]), P((25.0, 21.0, 15.4)[j], (28.0, 35.0, 39.0)[j])], (2.2, 0.7), 1.9, sway=ROW))
    side = rib(f"Side{k}", None, [P(1.8, 16.4), P(10.4, 13.4), P(11.4, 8.0), P(10.8, -14.0), P(9.6, -36.0), P(8.4, -52.0), P(2.0, -55.4)], (1.8, 1.7), 2.4)          # the tube
    limbs.append(side)
    for j in range(8):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (11.0, 3.0, -5.0, -13.0, -21.0, -29.0, -38.0, -47.0)[j] - S, 1.0, (2.4, 2.4), (2.3, 3.1, 2.5, 3.4, 2.4, 3.0, 2.5, 3.2)[j]))
    for j in range(8):          # the stones, stuck out by different amounts, some of them twigs
        z = 9.6 - 7.6 * j
        r0 = 11.2 - 0.36 * j
        o, l = ((4.6, 5.6), (7.4, 5.0), (3.6, 6.4), (5.6, 6.0), (8.4, 4.6), (3.8, 6.2), (6.6, 5.4), (4.2, 5.6))[j]
        e = min((K.along(side, i / 80)[0] for i in range(81)), key=lambda p: abs(p[2] + S - z))
        limbs.append(rib(f"Stone{k}_{j}", f"Side{k}", [e, P(r0 + o * 0.8, z + 0.6), P(r0 + o, z - l * 0.4), P(r0 + o * 0.7, z - l), P(r0 + 0.4, z - l + 0.6)], (3.0, 3.0), 2.0))
    for j in range(8):          # and stones over the back of it too, not only along the edges
        for q in (0.34, 0.66):
            h = next(x for x in limbs if x["name"] == f"Hoop{k}_{j}")
            c = K.along(h, q + 0.07 * (-1) ** j)[0]
            m = math.hypot(c[0], c[1])
            up = lambda u, dz, c=c, m=m: [c[0] * (1 + u / m), c[1] * (1 + u / m), c[2] + dz]
            limbs.append(rib(f"Chip{k}_{j}_{int(q * 100)}", h["name"], [c, up((3.4, 5.0, 2.6)[j % 3], -0.6), up((3.0, 4.4, 2.2)[j % 3], -4.0), up(0.4, -4.6)], (3.0, 3.0), 2.6, shell=True))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -9.0, -LONG + 2.0, step=4.0))
    prisms += K.plates(side, (0.32, 0.46, 0.60, 0.74, 0.86), (0.6, 2.0, 3.8))
membranes += [K.web("Face0", "Face1", 2)]
membranes.append(K.web(f"Side0", f"Side1", 2, every=9.0))
prisms.append(K.sting(tail, -LONG - 14.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Brow{k}", "Jaw{k}"] + [f"Hoop{{k}}_{j}" for j in range(8)] + [f"Stone{{k}}_{j}" for j in range(8)] + [f"Chip{{k}}_{j}_{q}" for j in range(8) for q in (34, 66)]
FORMS = {
    "Time": K.form(limbs, N, "one more stone. It said that an hour ago.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "some of the stones are sharp. That was on purpose.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Jaw{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "an extension has been approved.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the legs have gone on ahead to look for grit.", grow=[("thread", "Stride{k}_0", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Caddis",
    "premise": "It built the house first and will decide about the wings later.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Caddisfly larva (Limnephilus)", "kept": ["a tube of rough stones, no two alike", "six legs crowded at the front", "a small hard head"],
              "changed": ["no up: two faces the same", "a sting out of the back of the tube"], "vessel": "no hull is built of what it finds"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Six oars at the front and a wall behind."},
}
