"""The Ogcocephalus: dressed for something, and on foot.

THE REAL ANIMAL (Ogcocephalus darwini): the red-lipped batfish of the Galapagos, which swims badly and so walks about the sea
floor on its fins. It is flat, shaped like an arrowhead, with a horn for a nose, a small lure tucked under the horn, a beard, and
bright red lips turned down at the corners. Nobody knows for certain what the lips are for. It looks as if it does.

THE HYPERSEA'S: N = 2, one batfish from in front, standing up on its elbows: the horn, two eyes set wide, the enormous painted
mouth, a wide flat body going out to a point on each side, two bent arms and two small legs.

PRISMS: 2 on each side of the body (4) + 3 on each arm (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it takes a step. It considers the next one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 68.0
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
    top = rib(f"Pad{k}", None, [P(0.3, 1.8), P(5.0, -1.0), P(11.0, -4.0), P(19.0, -9.0), P(29.0, -18.0), P(38.0, -29.0), P(44.0, -38.0)], (2.0, 1.7), 2.8, sway=BOB)
    low = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.8, -14.6), P(5.0, -14.8), P(11.0, -17.4), P(16.4, -24.6), P(20.4, -35.0), P(42.0, -42.0)], (1.7, 1.4), 2.8, sway=BOB)
    limbs += [top, low]
    membranes.append(K.web(top, low, 4, every=2.8))
    limbs.append(shape(f"Horn{k}", core, [P(0.4, 0.0), P(3.4, -1.0), P(2.6, 7.0), P(0.4, 15.0)], (2.4, 1.8), 2.2))
    limbs.append(ring(f"Lamp{k}", top, 13.6, -10.0, 2.4, a, (1.8, 1.8)))
    limbs.append(shape(f"Lip{k}", core, [P(0.4, -19.6), P(4.0, -18.0), P(9.0, -20.4), P(13.6, -27.0), P(17.0, -37.0), P(12.0, -30.6), P(7.4, -26.6), P(0.4, -25.2)], (2.4, 1.9), 2.0))          # painted, and turned down at the corners
    limbs.append(shape(f"Pout{k}", core, [P(0.4, -27.6), P(6.6, -29.0), P(11.0, -33.0), P(14.4, -38.6), P(8.0, -38.0), P(0.4, -37.0)], (2.4, 1.9), 2.0))
    for j, (r, z) in enumerate(((2.0, -38.0), (6.0, -38.4), (10.0, -39.0))):          # a beard
        limbs.append(rib(f"Hair{k}_{j}", "Core", [near(core, P(0.0, -38.0)), P(r, z), P(r + 0.8, z - 3.6), P(r + 0.4, z - 7.0)], (2.4, 1.4), 2.4))
    belly = rib(f"Side{k}", "Core", [near(core, P(0.0, -47.0)), P(9.0, -46.6), P(17.0, -43.0), P(21.0, -36.0), P(32.0, -36.6), P(42.0, -39.0)], (2.0, 1.6), 3.0)
    under = rib(f"Fore{k}", "Core", [near(core, P(0.0, -57.0)), P(9.0, -57.6), P(18.0, -56.0), P(28.0, -51.6), P(41.0, -44.0)], (1.8, 1.4), 3.0)
    limbs += [belly, under]
    membranes.append(K.web(belly, under, 3, every=3.0))
    arm = shape(f"Reach{k}", belly, [near(belly, P(33.0, -40.6)), P(42.0, -46.0), P(50.0, -42.0), P(58.0, -44.0), P(58.0, -54.0), P(55.0, -66.0), P(62.0, -73.0), P(56.0, -72.0), P(53.0, -76.0), P(49.6, -72.0), P(44.0, -74.0), P(49.0, -65.0), P(50.0, -54.0), P(42.0, -53.0), near(belly, P(31.0, -40.0))], (1.9, 1.5), 2.6)          # an elbow
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    leg = shape(f"Stride{k}", under, [near(under, P(8.0, -57.4)), P(8.0, -62.0), P(5.0, -70.0), P(9.0, -76.0), P(13.0, -72.0), P(18.0, -74.0), P(14.0, -66.0), P(14.4, -60.0), near(under, P(15.0, -56.8))], (1.8, 1.4), 2.4)
    limbs.append(leg)
    prisms += K.plates(top, (0.62, 0.80), (0.6, 2.0, 4.0)) + K.plates(arm, (0.16, 0.26, 0.36), (0.6, 2.0, 3.8)) + K.plates(leg, (0.24,), (0.6, 2.0, 3.6))
for k in range(N):
    for part in (f"Horn{k}", f"Lip{k}", f"Pout{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Lip{k}", "Pout{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one step.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the horn.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more lipstick.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer stride.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ogcocephalus",
    "premise": "A flat fish standing up on its elbows with a horn for a nose and an enormous painted mouth, turned down. It walked here. It is not impressed.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ogcocephalus darwini (red-lipped batfish)", "kept": ["great painted lips", "it walks on its fins", "a horn on its nose"],
              "changed": ["the heart between its eyes", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 2.6, "feel": "Walks. Definitely walks."},
}
