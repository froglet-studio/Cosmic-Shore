"""The Asio: a piece of the tree.

THE REAL ANIMAL (Asio otus): the long-eared owl. By day it stands against a trunk, pulls its feathers in until it is as thin
as a branch, puts up its two long tufts, closes its eyes to slits, and is a piece of the tree. The tufts are not ears. The
ears are under the feathers at the side of the face, one higher than the other, so that a sound tells it up from down.

THE HYPERSEA'S: N = 2, one long-eared owl from in front, pulled in tall and thin on its bough: two long tufts close together,
two bright fans round the eyes with a V between them.

PRISMS: 1 on each cheek (2) + 5 down each side (10) + 1 sting = 13.
MOTION (science): none that you will notice.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 98.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 0.4), P(5.0, 1.0), P(11.0, -1.0), P(14.4, -8.0), P(13.6, -18.0), P(9.0, -25.0), P(0.5, -28.0)], (2.0, 1.7), 2.6, sway=BOB)
    # the bright V between the eyes is the head; each fan is a sheet of its own inside a dark rim
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(2.0, -4.0), P(7.0, -2.6), P(11.0, -5.6), P(11.6, -13.0), P(9.4, -20.0), P(5.0, -23.0), P(2.6, -20.0), P(1.6, -13.0), P(0.8, -9.0)], (1.8, 1.5), 2.2, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.6))
    c = near(mask, P(6.4, -3.0))
    fan = rib(f"Dish{k}", f"Mask{k}", [c] + [P(6.4 + 3.9 * math.sin(q * math.pi / 5), -12.6 + 7.4 * math.cos(q * math.pi / 5)) for q in range(11)], (1.7, 1.4), 2.2, sway=BOB)
    limbs.append(fan)
    limbs.append(ring(f"Lamp{k}", fan, 6.0, -11.0, 1.9, a, (1.7, 1.7)))
    limbs.append(shape(f"Beak{k}", core, [P(0.5, -12.0), P(1.8, -14.0), P(1.4, -18.4), P(0.5, -20.0)], (2.0, 1.5), 1.4))
    limbs.append(shape(f"Tuft{k}", head, [P(4.0, 0.0), P(5.0, 9.0), P(9.0, 21.0), P(12.0, 10.0), P(12.0, -2.4)], (1.9, 1.4), 2.6, sway=BOB))          # tall
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -29.0)), P(8.0, -26.0), P(13.0, -32.0), P(14.6, -46.0), P(13.6, -62.0), P(9.0, -76.0), P(0.5, -80.0)], (2.0, 1.6), 3.4)
    limbs.append(side)
    for j, z in enumerate((-37.0, -46.0, -55.0, -64.0)):          # long dark streaks
        r = 5.0 if j % 2 else 8.6
        limbs.append(rib(f"Streak{k}_{j}", "Core", [near(core, P(0.0, z + 2.0)), P(r - 1.6, z + 1.0), P(r, z - 2.6), P(r - 0.8, z - 8.0)], (2.8, 1.6), 2.6))
    wing = shape(f"Vane{k}", side, [P(12.6, -33.0), P(17.6, -42.0), P(18.0, -58.0), P(13.0, -76.0), P(8.0, -90.0), P(8.0, -78.0), P(12.6, -64.0), P(14.0, -48.0)], (1.7, 1.4), 3.0)
    limbs.append(wing)
    limbs.append(shape(f"Tread{k}", core, [P(1.6, -78.0), P(7.0, -78.0), P(7.4, -84.0), P(1.6, -84.0)], (1.8, 1.4), 1.8))

    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -83.0)), P(12.0, -83.4), P(23.9, -84.4), P(35.9, -82.0), P(46.0, -79.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -91.0)), P(12.0, -91.0), P(23.9, -90.8), P(35.9, -86.6), P(46.0, -79.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    prisms += K.plates(head, (0.50,), (0.6, 2.0, 3.6)) + K.plates(wing, (0.08, 0.16, 0.24, 0.32, 0.40), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 5, every=3.4)]
for k in range(N):
    for part in (f"Dish{k}", f"Beak{k}", f"Tuft{k}", f"Vane{k}", f"Tread{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}", "Tuft{k}"]
FORMS = {
    "Time": K.form(limbs, N, "nothing that you will notice.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both tufts.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "pulled in, and thin.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "taller, if anything.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Asio",
    "premise": "A very tall thin owl with two long tufts, standing against a branch and pretending to be part of it. It is quite good at it.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Asio otus (long-eared owl)", "kept": ["two long tufts close together", "pulled in as thin as a branch", "two bright fans with a V between"],
              "changed": ["the heart between the tufts", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.8, "feel": "A branch, and then an owl."},
}
