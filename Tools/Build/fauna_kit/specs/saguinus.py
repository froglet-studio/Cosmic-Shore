"""The Saguinus: a very small emperor.

THE REAL ANIMAL (Saguinus imperator): the emperor tamarin, a monkey the weight of a mug of tea with a white moustache down
to its elbows. The females have it too. The first man to describe it thought of the German emperor, and drew it curling up;
it hangs. A mother has twins, and the father carries them.

THE HYPERSEA'S: N = 2, one small monkey from in front, the heart on its forehead: round ears, round eyes, and the
moustache, wider than the rest of it, hanging to its elbows, over two thin arms and two long feet holding one branch.

PRISMS: 3 down each half of the moustache (6) + 2 along each side of the branch (4) + 1 on each flank (2) + 1 sting = 13.
MOTION (science): the head tilts; the moustache follows.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 90.0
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
    cap = rib(f"Cap{k}", None, [P(0.3, 1.9), P(9.0, 2.6), P(17.0, -2.0), P(21.0, -11.0), P(19.0, -21.0), P(12.0, -30.0), P(0.6, -34.0)], (1.9, 1.5), 2.4, sway=BOB)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -28.0)), P(8.0, -30.0), P(15.0, -37.0), P(17.0, -48.0), P(16.0, -62.0), P(12.0, -72.0), P(0.6, -78.0)], (1.9, 1.5), 4.0)
    limbs += [cap, side]
    limbs.append(shape(f"Ear{k}", cap, [P(18.4, -4.0), P(24.0, 2.4), P(32.0, 0.4), P(33.0, -8.4), P(27.0, -13.6), P(20.6, -11.0)], (1.4, 1.2), 2.2))
    mask = rib(f"Mask{k}", None, [P(0.4, -1.9), P(5.0, -3.2), P(12.0, -3.6), P(16.0, -8.6), P(15.4, -14.4), P(11.0, -17.6), P(5.0, -18.6), P(0.6, -20.0)], (1.6, 1.4), 2.2, sway=BOB)          # the bare dark face
    limbs.append(mask)
    limbs.append(ring(f"Lamp{k}", mask, 8.8, -9.8, 4.2, a, (1.6, 1.6)))
    limbs.append(ring(f"Iris{k}", limbs[-1], 8.8, -9.8, 1.7, a, (1.4, 1.4)))
    membranes += [K.web(cap, mask, 3, every=2.6), K.web(limbs[-2], limbs[-1], 2, every=2.0)]
    limbs.append(rib(f"Nose{k}", "Core", [near(core, P(0.0, -14.0)), P(3.0, -17.4), P(2.6, -20.0), P(0.5, -20.6)], (1.2, 1.1), 1.4))
    limbs.append(shape(f"Tash{k}", core, [P(0.6, -19.0), P(5.0, -16.6), P(13.0, -15.4), P(23.0, -17.4), P(33.0, -24.0), P(41.0, -35.0), P(45.0, -49.0), P(38.0, -41.0), P(29.0, -33.6), P(18.0, -28.6), P(8.0, -26.0), P(0.6, -23.4)], (1.7, 1.4), 3.0, sway=BOB))
    bough = rib(f"Bough{k}", "Core", [near(core, P(0.0, -80.0)), P(14.0, -79.0), P(30.0, -77.0), P(46.0, -77.6), P(62.0, -73.0)], (1.8, 1.3), 4.2)
    under = rib(f"BoughIn{k}", "Core", [near(core, P(0.0, -86.0)), P(14.0, -85.0), P(30.0, -82.6), P(46.0, -81.6), P(62.0, -74.0)], (1.7, 1.3), 4.2)
    limbs += [bough, under]
    membranes.append(K.web(bough, under, 3, every=3.0))
    tash = K.find(limbs, f"Tash{k}")
    for j, (r0, z0, r1, z1) in enumerate(((16.0, -21.0, 34.0, -40.0), (13.0, -23.6, 27.0, -39.0), (24.0, -21.0, 41.0, -52.0))):          # its hairs
        limbs.append(rib(f"Hair{k}_{j}", f"Tash{k}", [near(tash, P(r0, z0)), P(0.5 * (r0 + r1) + 2.6, 0.5 * (z0 + z1) + 2.6), P(r1, z1)], (1.4, 0.9), 4.0, sway=BOB))
    limbs.append(shape(f"Reach{k}", side, [P(14.0, -36.0), P(24.0, -45.0), P(31.0, -58.0), P(34.0, -72.0), P(31.0, -79.0), P(33.0, -87.0), P(37.0, -84.0), P(41.0, -87.0), P(41.0, -78.0), P(39.0, -70.0), P(35.6, -54.0), P(27.0, -40.0), P(17.0, -34.0)], (1.5, 1.2), 2.8))          # an arm, and the fingers over the branch
    K.splay(limbs[-1], a, 4.0)
    limbs.append(shape(f"Stride{k}", side, [P(14.0, -58.0), P(20.0, -64.0), P(20.0, -73.0), P(12.0, -80.0), P(8.0, -89.0), P(18.0, -88.0), P(25.0, -77.0), P(25.6, -63.0), P(17.0, -54.0)], (1.4, 1.2), 2.8))          # a knee, and a long foot
    K.splay(limbs[-1], a, -5.0)
    for j, (r, z) in enumerate(((50.0, -76.0), (60.0, -73.4))):          # leaves
        limbs.append(shape(f"Leaf{k}_{j}", bough, [P(r, z), P(r + 1.0, z + 8.0), P(r + 8.0, z + 15.0), P(r + 8.0, z + 6.0)], (1.2, 1.0), 2.4))
    prisms += K.plates(K.find(limbs, f"Tash{k}"), (0.27, 0.35, 0.43), (0.6, 2.0, 4.4)) + K.plates(under, (0.55, 0.78), (0.6, 2.0, 4.4)) + K.plates(side, (0.55,), (0.6, 2.0, 4.4))
membranes += [K.web("Side0", "Side1", 5, every=4.0)]
for k in range(N):
    for part in (f"Ear{k}", f"Tash{k}", f"Reach{k}", f"Stride{k}", f"Leaf{k}_0", f"Leaf{k}_1"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, [f"Web{w}{k}{w}{k}In" for w in ("Ear",) for k in range(N)] + [f"WebLeaf{k}_{j}Leaf{k}_{j}In" for k in range(N) for j in range(2)], 0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Ear{k}", "Nose{k}", "Hair{k}_0", "Hair{k}_1", "Hair{k}_2", "Leaf{k}_0", "Leaf{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "a leap, and the moustache after.", grow=[("stream", "Tash{k}", 0.50, (0.8, 0.0, -0.8), 18.0)]),
    "Charge": K.form(limbs, N, "his majesty is displeased.", grow=[("blade", "Cap{k}", 0.40, (0.8, 0.3, 1.0), 13.0)], thorns=["Bough{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "twins, and he carries them.", grow=[("prop", "BoughIn{k}", 0.60, (0.3, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "every tree in the empire.", grow=[("thread", "Bough{k}", 0.70, (1.0, 0.0, 0.6), 28.0)]),
}


SPEC = {
    "species": "Saguinus",
    "premise": "A very small monkey with a very large white moustache, sitting very straight on a branch. It is for being taken seriously.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Saguinus imperator (emperor tamarin)", "kept": ["the moustache, wider than the monkey", "round ears and round eyes", "two long feet on one branch"],
              "changed": ["the heart on its forehead, like a star on a crown"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 25.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.9, "feel": "Quick, light, and full of its own importance."},
}
