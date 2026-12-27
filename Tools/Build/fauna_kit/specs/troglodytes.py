"""The Troglodytes: a stem, stripped of its leaves.

THE REAL ANIMAL (Pan troglodytes): the chimpanzee. It chooses a stem, pulls off the leaves, puts it down the hole in a termite
mound, waits, and draws it out covered in termites. In West Africa it carries one stone to use as an anvil and another as a
hammer, and it takes a young one about seven years to learn to crack a nut.

THE HYPERSEA'S: N = 2, one chimpanzee from in front, down on its knuckles: a bare face in a dark ruff, big ears that stand
straight out, a bar of a brow, and long arms.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 on each arm (8) + 1 sting = 13.
MOTION (science): it is thinking about it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.6), P(14.4, -2.4), P(17.0, -10.0), P(15.6, -19.0), P(12.0, -27.0), P(6.0, -31.0), P(0.5, -32.0)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -5.6), P(6.0, -4.6), P(11.0, -7.0), P(11.6, -12.0), P(9.0, -15.6), P(11.0, -20.0), P(9.4, -25.6), P(4.0, -28.0), P(0.5, -28.4)], (1.9, 1.6), 2.6, sway=BOB)          # the ruff stops here
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.6))
    brow = shape(f"Brow{k}", core, [P(0.5, -5.8), P(5.0, -6.0), P(10.0, -8.0), P(9.6, -9.8), P(5.0, -8.6), P(0.5, -8.2)], (1.8, 1.4), 1.8)
    limbs.append(brow)
    c = near(brow, P(5.6, -8.8))
    limbs.append(rib(f"Lamp{k}", f"Brow{k}", [c] + [P(5.6 + 1.8 * math.sin(q * math.pi / 3), -11.6 + 1.8 * math.cos(q * math.pi / 3)) for q in range(7)], (1.8, 1.5), 1.4))
    limbs.append(shape(f"Muzzle{k}", core, [P(0.5, -15.0), P(3.4, -15.4), P(7.6, -18.0), P(8.4, -21.4), P(5.0, -22.6), P(0.5, -22.4)], (1.8, 1.4), 1.8))          # a long upper lip
    limbs.append(shape(f"Lip{k}", core, [P(0.5, -23.8), P(6.4, -23.8), P(4.4, -26.4), P(0.5, -26.8)], (1.8, 1.4), 1.8))
    limbs.append(shape(f"Ear{k}", head, [P(16.0, -5.0), P(21.0, -1.6), P(27.0, -3.4), P(29.0, -10.0), P(25.0, -17.0), P(19.6, -17.4), P(16.4, -14.0)], (1.8, 1.4), 2.2))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -34.0)), P(12.0, -31.0), P(19.0, -36.0), P(20.0, -48.0), P(17.0, -60.0), P(10.0, -65.0), P(0.5, -66.0)], (2.0, 1.6), 3.4)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(14.0, -31.6), P(25.0, -31.0), P(32.0, -38.0), P(33.0, -50.0), P(30.6, -62.0), P(33.6, -70.0), P(32.0, -77.0), P(23.0, -77.4), P(20.6, -71.0), P(23.0, -62.0), P(23.0, -50.0), P(19.6, -42.0)], (1.9, 1.5), 3.0)          # long, and down on its knuckles
    limbs.append(arm)
    K.splay(arm, a, 7.0)
    leg = shape(f"Stride{k}", side, [P(6.0, -62.0), P(16.0, -59.0), P(18.6, -66.0), P(14.0, -72.0), P(17.0, -77.4), P(5.0, -77.4), P(6.0, -71.0)], (1.7, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, -6.0)
    prisms += K.plates(K.find(limbs, f"Ear{k}"), (0.56,), (0.6, 2.0, 4.0)) + K.plates(head, (0.72,), (0.6, 2.0, 3.8)) + K.plates(arm, (0.12, 0.20, 0.28, 0.36), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 5, every=3.6)]
for k in range(N):
    for part in (f"Brow{k}", f"Lamp{k}", f"Muzzle{k}", f"Lip{k}", f"Ear{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Ear{k}", "Muzzle{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "thinking about it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a stem, stripped.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "knuckles down.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "arms out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Troglodytes",
    "premise": "An animal down on its knuckles with a bare face, a heavy brow and big ears standing straight out. It is choosing a stem.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 3.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pan troglodytes (chimpanzee)", "kept": ["big ears standing straight out", "a bare face with a bar of a brow", "down on its knuckles"],
              "changed": ["the heart at the top of its head", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8, "feel": "Clever hands, a sudden charge."},
}
