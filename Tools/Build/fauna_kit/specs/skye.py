"""The Skye: the dog that would not leave.

THE REAL ANIMAL (Canis familiaris, the Skye terrier): from the island of Skye, bred to go to ground after foxes and otters among
the rocks. It is twice as long as it is high, and its coat falls dead straight from a parting to the floor. Greyfriars Bobby was
one: the story is that he sat by a grave in Edinburgh for fourteen years. In some years now fewer than fifty pups are born.

THE HYPERSEA'S: N = 2, one dog from in front: two tall ears standing up with fringes, hair parted down the middle of the head and
falling past the eyes on both sides like curtains, a button nose, a beard, and a skirt of straight hair right down to the ground.

PRISMS: 1 on each ear side (2) + 5 down each side of the hair (10) + 1 sting = 13.
MOTION (science): the hem moves. There must be feet.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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


HAIR = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.5, "pow": 1.6}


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
    head = shape(f"Pad{k}", core, [P(0.5, 1.4), P(6.0, 0.6), P(12.0, -4.0), P(17.0, -12.0), P(20.0, -22.0), P(22.0, -34.0), P(17.0, -32.0), P(13.4, -35.0), P(12.0, -24.0), P(10.6, -16.0), P(7.0, -9.6), P(3.0, -7.0)], (2.0, 1.6), 2.4, sway=HAIR)          # curtains
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(5.0, 0.8)), P(8.0, 7.0), P(13.6, 13.6), P(16.4, 5.0), near(head, P(13.4, -5.6))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(ear)
    eye_ = shape(f"Bead{k}", head, [near(head, P(9.4, -13.6)), P(6.4, -12.0), P(3.6, -14.0), P(4.6, -17.0), P(7.6, -18.0), near(head, P(10.8, -16.6))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 6.2, -15.0, 1.1, a, (1.6, 1.6), step=0.8))
    nose = shape(f"Nose{k}", core, [P(0.4, -17.6), P(2.8, -18.0), P(2.4, -20.8), P(0.4, -22.0)], (3.0, 2.4), 1.5, sway=BOB)
    limbs.append(nose)
    beard = shape(f"Lip{k}", core, [P(0.4, -24.0), P(4.0, -21.6), P(8.6, -23.0), P(10.0, -30.0), P(9.6, -39.0), P(6.6, -36.6), P(4.6, -42.0), P(2.0, -38.0), P(0.4, -43.0)], (2.0, 1.6), 2.2, sway=HAIR)
    limbs.append(beard)
    for j, (r0, r1, z0, z1) in enumerate(((0.8, 7.6, -46.0, -86.0), (9.6, 17.0, -42.0, -88.0), (19.0, 27.0, -37.0, -87.0))):          # straight to the floor, in locks
        lock = shape(f"Side{k}" if j == 2 else f"Lock{k}_{j}", core, [P(r0, z0), P((r0 + r1) / 2, z0 + 2.0), P(r1, z0 - 1.0), P(r1 + 1.6 * j + 1.4, z0 - 20.0), P(r1 + 2.0 * j + 1.6, z1 + 3.0), P(r1 + 1.6 * j - 2.0, z1 - 2.0), P(r0 + 1.8 * j + 2.0, z1 + 1.6), P(r0 + 1.8 * j, z1 - 2.6), P(r0 + 1.0 * j, z0 - 22.0)], (2.0, 1.6), 3.0, sway=HAIR)
        limbs.append(lock)
    prisms += K.plates(head, (0.24, 0.36), (0.6, 1.8, 3.4)) + K.plates(limbs[-1], (0.26, 0.36, 0.46), (0.6, 2.0, 3.8)) + K.plates(limbs[-2], (0.50,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Bead{k}", f"Nose{k}", f"Lip{k}", f"Lock{k}_0", f"Lock{k}_1", f"Side{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "Nose{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the hem moves.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it went after otters.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two more yards of silk.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer train.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Skye",
    "premise": "A long low dog behind two curtains of its own hair, with a skirt down to the ground. It has decided to wait here for somebody. It is prepared to wait.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Skye terrier)", "kept": ["straight hair to the floor", "a parting down the middle", "tall ears standing up"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.7, "feel": "Glides, as if on wheels."},
}
