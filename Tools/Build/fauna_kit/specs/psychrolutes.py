"""The Psychrolutes: fine where it was.

THE REAL ANIMAL (Psychrolutes marcidus): the blobfish of the deep sea off Australia. Half a mile down it looks like any other
fish. It has almost no muscle and no swim bladder: its flesh is a jelly a little lighter than water, so it floats just off the
bottom and opens its mouth when something passes. Brought up to the air it slumps into the face for which it is famous, and
which it has never seen.

THE HYPERSEA'S: N = 2, one blobfish from in front: a great soft pear of a head, a nose hanging down over the mouth, a very
wide mouth turned down at the ends, two small lamps, and a fin at each side.

PRISMS: 4 on each side (8) + 2 on each fin (4) + 1 sting = 13.
MOTION (science): it floats. Something may pass.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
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


WAFT = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.4, "pow": 1.4}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.0), P(15.0, -4.0), P(19.0, -13.0), P(23.0, -23.0), P(30.0, -31.0), P(34.0, -41.0), P(31.0, -50.0), P(20.0, -55.0), P(0.5, -56.0)], (2.0, 1.7), 3.0, sway=BOB)          # a pear, slumped
    lip = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -14.0), P(0.6, -30.0), P(8.0, -30.4), P(17.0, -33.0), P(24.6, -41.0), P(22.6, -42.6), P(15.0, -37.0), P(7.0, -34.4), P(0.5, -34.0)], (2.0, 1.7), 2.8, sway=BOB)          # the mouth, turned down
    limbs += [head, lip]
    membranes.append(K.web(head, lip, 5, every=3.0))
    limbs.append(ring(f"Lamp{k}", head, 11.6, -13.0, 2.3, a, (1.7, 1.7)))
    limbs.append(shape(f"Nose{k}", core, [P(0.5, -12.0), P(3.4, -14.0), P(5.4, -20.0), P(7.0, -26.0), P(5.0, -31.6), P(0.5, -33.0)], (2.0, 1.6), 2.0, sway=BOB))          # and the nose hanging over it
    limbs.append(rib(f"Fold{k}_0", f"Pad{k}", [near(head, P(20.0, -16.0)), P(17.0, -20.0), P(15.6, -25.0), P(18.0, -30.0)], (2.6, 1.6), 2.6))
    limbs.append(rib(f"Fold{k}_1", "Core", [near(core, P(0.0, -44.0)), P(8.0, -44.6), P(16.0, -48.6)], (2.6, 1.6), 2.8))
    fin = shape(f"Vane{k}", head, [P(31.0, -33.0), P(40.0, -30.0), P(49.0, -33.0), P(53.0, -41.0), P(49.0, -49.0), P(40.0, -51.0), P(32.0, -47.0)], (1.7, 1.4), 2.8, sway=WAFT)
    limbs.append(fin)
    K.splay(fin, a, 6.0)
    for j, (r, z) in enumerate(((48.0, -35.0), (51.0, -41.0), (48.0, -47.0))):
        limbs.append(rib(f"Ray{k}_{j}", f"Pad{k}", [near(head, P(33.0, -40.0)), P((33.0 + r) / 2, (-40.0 + z) / 2), P(r, z)], (2.4, 1.4), 3.4))
        K.splay(limbs[-1], a, 6.0)
    prisms += K.plates(head, (0.28, 0.38, 0.48, 0.74), (0.6, 2.0, 4.2)) + K.plates(fin, (0.26, 0.44), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Nose{k}", f"Vane{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 1.0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "something may pass.", grow=[("stream", "Vane{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the mouth.", grow=[("blade", "Vane{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "jelly.", grow=[("prop", "Vane{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a wider mouth.", grow=[("thread", "Vane{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Psychrolutes",
    "premise": "A great soft fish with a hanging nose and a very wide mouth turned down at both ends. It is not sad. It was fine where it was.",
    "role": "predator",
    "symmetry": N,
    "lead": 3.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Psychrolutes marcidus (blobfish)", "kept": ["a slumped soft head", "a nose hanging over the mouth", "a wide mouth turned down at the ends"],
              "changed": ["the heart on its brow", "one fish made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 3.4, "feel": "Slow, soft, and unbothered."},
}
