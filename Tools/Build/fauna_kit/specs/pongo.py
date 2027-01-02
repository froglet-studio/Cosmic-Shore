"""The Pongo: the old man of the forest, thinking it over.

THE REAL ANIMAL (Pongo pygmaeus): the Bornean orangutan. A grown male gets a pad of fat on each side of the face, as wide as
a dinner plate, and a throat sac, and arms seven feet from hand to hand. He lives alone, sleeps in a new nest every night,
and tells everyone the evening before which way he is going in the morning.

THE HYPERSEA'S: N = 2, one great ape from in front, hanging by both arms from a bough: the small dark face between two
cheek pads, the heart on its brow, the long shaggy arms going up and out, short legs folded under.

PRISMS: 3 on each arm (6) + 2 down each side (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): a slow swing; a long look; a slow swing back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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
    pad = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 4.6), P(13.0, 3.6), P(20.0, 0.0), P(25.0, -8.0), P(25.0, -18.0), P(20.0, -26.0), P(12.0, -31.0), P(0.6, -33.0)], (2.0, 1.7), 2.6, sway=BOB)          # the cheek
    mask = rib(f"Mask{k}", None, [P(0.3, -1.8), P(4.0, -2.4), P(8.0, -3.4), P(10.4, -7.0), P(9.4, -12.0), P(9.0, -17.0), P(9.6, -22.0), P(6.4, -27.0), P(0.6, -28.4)], (1.8, 1.5), 2.4, sway=BOB)
    limbs += [pad, mask]
    membranes.append(K.web(pad, mask, 3, every=2.6))
    limbs.append(ring(f"Lamp{k}", mask, 4.8, -8.4, 1.9, a, (1.5, 1.5)))
    muzzle = rib(f"Muzzle{k}", "Core", [near(core, P(0.0, -13.0)), P(3.4, -14.6), P(6.0, -19.0), P(5.4, -24.0), P(0.6, -26.0)], (1.6, 1.4), 2.0)
    limbs.append(muzzle)
    limbs.append(rib(f"Smile{k}", "Core", [near(core, P(0.0, -21.6)), P(3.0, -21.2), P(5.4, -19.6)], (1.5, 1.3), 1.6))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -31.0)), P(12.0, -31.0), P(22.0, -36.0), P(26.0, -47.0), P(25.0, -60.0), P(18.0, -71.0), P(0.6, -76.0)], (2.0, 1.6), 3.4)
    limbs.append(side)
    limbs.append(shape(f"Reach{k}", side, [P(17.0, -32.0), P(29.0, -25.0), P(40.0, -14.0), P(48.0, -3.0), P(52.0, 6.0), P(59.0, 6.4), P(58.0, -4.0), P(55.0, -14.0), P(50.0, -25.0), P(43.0, -35.0), P(34.0, -43.0), P(25.6, -47.0)], (1.8, 1.4), 3.4))          # an arm, up to the bough
    for j, (r0, z0, r1, z1) in enumerate(((55.0, -14.0, 58.0, -26.0), (50.0, -25.0, 52.0, -38.0), (44.0, -34.0, 45.0, -48.0), (37.0, -41.0, 37.0, -56.0), (30.0, -46.0, 31.0, -62.0))):          # its long hair, hanging
        limbs.append(shape(f"Hair{k}_{j}", limbs[-1 - j], [P(r0 + 1.6, z0 + 3.0), P(r1 + 1.0, z1 + 4.0), P(r1 - 1.6, z1), P(r0 - 7.0, z0 - 4.0)], (1.5, 1.0), 3.4))
    limbs.append(shape(f"Stride{k}", side, [P(20.0, -62.0), P(33.0, -61.0), P(39.0, -68.0), P(32.0, -76.0), P(23.0, -80.0), P(15.0, -82.0), P(9.0, -89.0), P(8.6, -83.0), P(3.6, -83.0), P(9.0, -78.0), P(22.0, -74.0), P(27.0, -69.0), P(19.0, -70.0)], (1.6, 1.3), 3.0))          # a short leg, folded
    top = rib(f"Bough{k}", f"Reach{k}", [near(K.find(limbs, f"Reach{k}"), P(56.0, 6.6)), P(48.0, 7.4), P(40.0, 7.0), P(33.0, 8.0)], (1.8, 1.4), 3.0)
    limbs.append(top)
    limbs.append(rib(f"BoughOut{k}", f"Reach{k}", [near(K.find(limbs, f"Reach{k}"), P(56.0, 6.6)), P(64.0, 6.0), P(72.0, 2.0), P(78.0, -5.0)], (1.8, 1.2), 3.0))
    limbs.append(rib(f"BoughIn{k}", f"Reach{k}", [near(K.find(limbs, f"Reach{k}"), P(55.0, 1.0)), P(48.0, 3.4), P(40.0, 3.4), P(33.0, 7.0)], (1.6, 1.3), 3.0))
    membranes.append(K.web(top, limbs[-1], 2, every=3.4))
    limbs.append(rib(f"BoughLow{k}", f"Reach{k}", [near(K.find(limbs, f"Reach{k}"), P(56.0, 1.0)), P(64.0, 1.6), P(71.0, -1.6), P(78.0, -5.0)], (1.6, 1.2), 3.0))
    membranes.append(K.web(limbs[-3], limbs[-1], 2, every=3.4))
    for j, (r, z) in enumerate(((66.0, 5.0), (74.0, 0.0))):
        limbs.append(shape(f"Leaf{k}_{j}", K.find(limbs, f"BoughOut{k}"), [P(r, z), P(r + 1.0, z - 9.0), P(r + 7.0, z - 16.0), P(r + 7.0, z - 7.0)], (1.3, 1.0), 2.6))
    prisms += K.plates(K.find(limbs, f"Reach{k}"), (0.60, 0.70, 0.80), (0.6, 2.0, 4.4)) + K.plates(side, (0.50, 0.70), (0.6, 2.0, 4.4)) + K.plates(K.find(limbs, f"Stride{k}"), (0.40,), (0.6, 2.0, 4.4))
membranes += [K.web("Side0", "Side1", 5, every=3.4), K.web("Muzzle0", "Muzzle1", 3, every=2.6)]
for k in range(N):
    for part in [f"Lamp{k}", f"Reach{k}", f"Stride{k}", f"Leaf{k}_0", f"Leaf{k}_1"] + [f"Hair{k}_{j}" for j in range(5)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In"] + [f"WebLeaf{k}_{j}Leaf{k}_{j}In" for j in range(2)] + [f"WebHair{k}_{j}Hair{k}_{j}In" for j in range(5)], 0)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Smile{k}", "Muzzle{k}", "Leaf{k}_0", "Leaf{k}_1"] + [f"Hair{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "tomorrow, that way.", grow=[("stream", "Stride{k}", 0.50, (0.6, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "a call that carries a mile.", grow=[("blade", "Reach{k}", 0.70, (0.6, 0.3, 1.0), 12.0)], thorns=["BoughOut{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a face as wide as a dinner plate.", grow=[("prop", "Side{k}", 0.70, (0.6, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "alone, and quite all right.", grow=[("thread", "BoughOut{k}", 0.80, (1.0, 0.0, -0.3), 26.0)]),
}


SPEC = {
    "species": "Pongo",
    "premise": "A great shaggy ape hanging by both arms from a bough, a small dark face between two cheeks like plates, thinking it over. It is for taking your time.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pongo pygmaeus (Bornean orangutan)", "kept": ["two great cheek pads", "long shaggy arms", "short folded legs"],
              "changed": ["the heart on its brow", "one ape made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 25.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.5, "feel": "A long slow swing from hand to hand."},
}
