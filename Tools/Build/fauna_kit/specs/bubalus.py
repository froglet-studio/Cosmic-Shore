"""The Bubalus: only the top of it.

THE REAL ANIMAL (Bubalus bubalis): the water buffalo of Asia. It has few sweat glands, so on a hot day it walks into the river
until there is nothing to be seen but a flat nose, two eyes and a pair of horns like a new moon, and stays there. Wide hooves
carry it over mud that would hold anything else fast. A white bird generally sits on it.

THE HYPERSEA'S: N = 2, one water buffalo from in front, in the river to its chin: enormous ribbed horns, flat and back and
round in a crescent, ears held out under them, a broad wet nose, and rings going out over the water.

PRISMS: 4 on each horn (8) + 1 on each ear (2) + 1 on each cheek (2) + 1 sting = 13.
MOTION (science): it breathes out. The rings go out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.0), P(7.0, 0.6), P(12.0, -3.0), P(13.6, -11.0), P(11.0, -21.0), P(9.6, -30.0), P(12.0, -36.0), P(11.0, -42.0), P(0.5, -43.0)], (2.0, 1.7), 2.8, sway=BOB)
    limbs.append(head)
    horn = shape(f"Reach{k}", head, [P(11.0, -1.6), P(22.0, -4.0), P(35.0, -4.0), P(47.0, 1.0), P(54.0, 9.0), P(57.0, 16.0), P(56.6, 6.0), P(50.0, -5.6), P(38.0, -13.0), P(24.0, -14.0), P(12.6, -10.4)], (2.0, 1.6), 3.4, sway=BOB)          # a new moon
    limbs.append(horn)
    for j, (r, z, u, v) in enumerate(((17.0, -3.0, 18.0, -12.6), (24.0, -4.4, 25.0, -14.0), (31.0, -4.4, 32.0, -13.8), (38.0, -3.0, 40.0, -11.8), (45.0, 0.0, 48.0, -7.0))):          # ribs across it
        limbs.append(rib(f"Band{k}_{j}", f"Reach{k}", [near(horn, P(r, z)), P((r + u) / 2 - 0.8, (z + v) / 2), P(u, v)], (3.0, 2.4), 3.0, sway=BOB))
    limbs.append(ring(f"Lamp{k}", head, 9.4, -14.0, 1.7, a, (1.6, 1.6)))
    limbs.append(shape(f"Muzzle{k}", core, [P(0.5, -31.0), P(7.0, -31.6), P(10.0, -35.6), P(7.0, -39.0), P(0.5, -39.0)], (2.0, 1.6), 2.0))
    limbs.append(ring(f"LampNose{k}", head, 5.2, -35.0, 1.2, a, (1.6, 1.6)))
    ear = shape(f"Ear{k}", head, [P(13.0, -14.0), P(20.0, -17.0), P(30.0, -19.0), P(35.0, -24.0), P(28.0, -28.0), P(18.0, -26.0), P(12.0, -20.6)], (1.7, 1.4), 2.6)
    limbs.append(ear)
    K.splay(ear, a, -5.0)
    for j, (r0, r1, z) in enumerate(((14.0, 40.0, -44.0), (6.0, 52.0, -51.0), (18.0, 60.0, -58.0))):          # the river, going out in rings
        up = rib(f"Wave{k}_{j}", "Core", [near(core, P(0.0, z - 1.0)), P(r0 * 0.6, z - 0.6), P(r0 + (r1 - r0) * 0.3, z - 2.0), P(r0 + (r1 - r0) * 0.65, z - 0.4), P(r1, z + 2.0)], (1.8, 1.3), 4.0)
        dn = rib(f"Trough{k}_{j}", "Core", [near(core, P(0.0, z - 4.4)), P(r0 * 0.6, z - 4.0), P(r0 + (r1 - r0) * 0.3, z - 5.0), P(r0 + (r1 - r0) * 0.65, z - 3.4), P(r1, z + 1.4)], (1.6, 1.2), 4.0)
        limbs += [up, dn]
        membranes.append(K.web(up, dn, 2, every=4.0))
    prisms += K.plates(horn, (0.62, 0.70, 0.78, 0.86), (0.6, 2.2, 4.4)) + K.plates(ear, (0.36,), (0.6, 2.0, 4.0)) + K.plates(head, (0.56,), (0.6, 2.0, 4.0))
membranes += [K.web("Pad0", "Pad1", 5, every=3.0)]
for k in range(N):
    for part in (f"Reach{k}", f"Muzzle{k}", f"Ear{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1"], 1.0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Reach{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the rings go out.", grow=[("stream", "Ear{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both points.", grow=[("blade", "Ear{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "under the water, a great deal more of it.", grow=[("prop", "Ear{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a wider moon.", grow=[("thread", "Ear{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Bubalus",
    "premise": "A flat wet nose, two eyes, and a pair of horns like a new moon, all standing out of the river. The rest of it is down there somewhere.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bubalus bubalis (water buffalo)", "kept": ["ribbed horns in a wide crescent", "in the river to its chin", "ears held out under the horns"],
              "changed": ["the heart between the horns", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 3.0, "feel": "Wide, slow, and very hard to stop."},
}
