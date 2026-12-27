"""The Opistognathus: a mouthful.

THE REAL ANIMAL (Opistognathus): the jawfish, a fish as long as a finger that lives upright in a hole in the sand, which it
builds out of pebbles with its mouth. When there are eggs the father carries them, four hundred at a time, in that same mouth,
and does not eat for a week. Now and then he spits them half out, turns them over, and takes them in again.

THE HYPERSEA'S: N = 2, one jawfish from in front, up to its chest in its burrow: two enormous ringed lamps at the top of the
head, and a mouth as wide as it goes with the eggs in it.

PRISMS: 2 on each cheek (4) + 1 on each fin (2) + 3 on each side of the burrow wall (6) + 1 sting = 13.
MOTION (science): it rises a little, turns the eggs over, and sinks again.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 72.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 0.4), P(4.0, 0.0), P(9.0, 3.0), P(15.0, 3.4), P(20.6, -1.0), P(22.0, -8.0), P(22.6, -17.0), P(23.0, -27.0), P(20.0, -36.0), P(12.0, -42.0), P(0.5, -44.0)], (2.0, 1.7), 2.6, sway=BOB)          # the eyes make two hills on top
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -8.0), P(0.6, -15.0), P(7.0, -15.4), P(14.0, -18.0), P(18.0, -24.0), P(16.0, -31.0), P(9.0, -36.0), P(0.5, -37.6)], (1.8, 1.5), 2.4, sway=BOB)          # the mouth
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=3.2))
    limbs.append(ring(f"Lamp{k}", head, 11.6, -5.6, 4.0, a, (1.7, 1.7)))
    clutch = rib(f"Clutch{k}", f"Mask{k}", [near(mask, P(5.0, -15.4)), P(3.6, -20.6), P(10.4, -22.4), P(7.0, -27.0), P(13.2, -28.6), P(8.6, -32.6), P(2.6, -31.6)], (0.8, 0.7), 3.4)          # a thread through them all
    limbs.append(clutch)
    for j, (r, z) in enumerate(((3.6, -20.6), (10.4, -22.4), (7.0, -27.0), (13.2, -28.6), (8.6, -32.6), (2.8, -31.6))):          # the eggs
        c = near(clutch, P(r, z))
        limbs.append(rib(f"Egg{k}_{j}", f"Clutch{k}", [c] + [P(r + 2.6 * math.cos(q * math.pi / 3 + 0.5), z + 2.6 * math.sin(q * math.pi / 3 + 0.5)) for q in range(7)] + [c], (1.5, 1.3), 2.4))
    fin = shape(f"Fin{k}", head, [P(21.0, -31.0), P(29.0, -26.0), P(37.0, -26.0), P(40.0, -33.0), P(35.0, -40.0), P(26.0, -41.0), P(20.0, -37.0)], (1.6, 1.3), 2.4, sway=WAFT)
    limbs.append(fin)
    K.splay(fin, a, 6.0)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -41.0)), P(12.0, -41.0), P(17.0, -46.0), P(17.6, -56.0), P(16.0, -66.0), P(0.5, -68.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wall = rib(f"Wall{k}", f"Side{k}", [near(side, P(17.0, -47.0)), P(27.0, -50.0), P(41.0, -54.0), P(42.0, -64.0), P(28.0, -62.0), P(24.0, -73.0), P(9.0, -76.0)], (0.8, 0.7), 5.0)
    limbs.append(wall)
    for j, (r, z, w, h) in enumerate(((27.0, -50.0, 6.6, 5.0), (28.0, -61.6, 7.0, 5.4), (24.0, -73.0, 7.4, 5.0), (41.0, -53.6, 5.6, 4.4), (42.0, -65.0, 6.0, 5.0), (9.0, -76.0, 7.0, 4.6))):          # the pebbles
        c = near(wall, P(r, z))
        limbs.append(rib(f"Stone{k}_{j}", f"Wall{k}", [c, P(r - w, z - 1.0), P(r - w * 0.6, z + h * 0.8), P(r + w * 0.3, z + h), P(r + w, z + h * 0.2), P(r + w * 0.7, z - h * 0.8), P(r - w * 0.2, z - h), P(r - w * 0.8, z - h * 0.7), c], (1.7, 1.4), 4.4))
    prisms += K.plates(head, (0.56, 0.68), (0.6, 2.0, 4.0)) + K.plates(fin, (0.34,), (0.6, 2.0, 4.0))
    for j in (0, 1, 2):
        prisms += K.plates(K.find(limbs, f"Stone{k}_{j}"), (0.5,), (0.6, 2.2, 4.6))
membranes += [K.web("Side0", "Side1", 5, every=4.0)]
for k in range(N):
    for part in [f"Fin{k}"] + [f"Egg{k}_{j}" for j in range(6)] + [f"Stone{k}_{j}" for j in range(6)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.8)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}"] + [f"Egg{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "a week without supper.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the wall, thrown at you.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "four hundred, exactly.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wider.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Opistognathus",
    "premise": "A fish standing up in a hole in the sand with enormous eyes and its mouth full of eggs. It cannot answer you at the moment.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Opistognathus (jawfish)", "kept": ["a mouth full of eggs", "enormous eyes on top of the head", "it stands in a hole lined with pebbles"],
              "changed": ["the heart between the eyes", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 2.0, "feel": "Bobs up, and bobs down."},
}
