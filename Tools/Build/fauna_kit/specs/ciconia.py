"""The Ciconia: a pair of storks, home.

THE REAL ANIMAL (Ciconia ciconia): the white stork. It has no voice. A pair greets by throwing back their heads and
rattling their bills like sticks on a fence, and they do it every time one of them comes home. The nest goes on the same
roof every year with more sticks on top, until it weighs more than a car, and sparrows rent the lower floors.

THE HYPERSEA'S: N = 2, a tall bird to each side, side on, bill to bill over the heart, dark at the wing, standing on long
legs in one great nest of sticks, with a chick's open bill showing over the rim on each side of the middle.

PRISMS: 4 along each back (8) + 2 along the rim of the nest on each side (4) + 1 sting = 13.
MOTION (science): a rattle of the bills, a bow, a rattle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 102.0
BOW = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.3, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)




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
    back = rib(f"Upper{k}", None, [P(0.3, -1.8), P(10.0, 0.2), P(20.0, 2.8), P(26.0, 5.0), P(32.0, 4.0), P(35.0, -1.0), P(34.4, -8.0), P(35.0, -15.0), P(40.0, -20.0), P(50.0, -24.0), P(60.0, -31.0), P(70.0, -42.0)], (1.9, 1.4), 3.0)
    low = rib(f"Lower{k}", f"Upper{k}", [near(back, P(0.4, -1.8)), P(10.0, -2.6), P(20.0, -2.2), P(26.0, -3.6), P(28.4, -8.0), P(27.4, -14.0), P(26.0, -20.0), P(28.4, -30.0), P(36.0, -38.0), P(46.0, -41.0), P(56.0, -41.0), P(70.0, -42.0)], (1.7, 1.4), 3.0)
    limbs += [back, low]
    membranes.append(K.web(back, low, 3, every=2.6))
    ring = [P(28.0 + 1.3 * math.cos(t * math.pi / 3), 1.6 + 1.3 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Upper{k}", [near(back, ring[1])] + ring[1:] + ring[1:2], (1.0, 1.0), 1.4))
    limbs.append(shape(f"Sail{k}", back, [P(42.0, -21.0), P(39.0, -27.0), P(44.0, -34.0), P(54.0, -39.0), P(66.0, -45.0), P(78.0, -52.0), P(70.0, -41.0), P(60.0, -30.0), P(50.0, -23.4)], (1.5, 1.2), 3.0))          # the dark of the wing
    rim = rib(f"Rim{k}", "Core", [[0, 0, -74.0], P(9.0, -71.0), P(17.0, -74.0), P(26.0, -71.0), P(35.0, -73.6), P(44.0, -70.0), P(52.0, -72.6), P(62.0, -68.0)], (2.0, 1.6), 3.4)
    base = rib(f"Bowl{k}", "Core", [[0, 0, -100.0], P(10.0, -102.0), P(19.0, -98.0), P(29.0, -99.0), P(37.0, -93.0), P(47.0, -92.0), P(54.0, -84.0), P(66.0, -79.0)], (1.8, 1.6), 3.4)
    limbs += [rim, base]
    membranes.append(K.web(rim, base, 3, every=3.4))
    for j, (r, z, r1, z1) in enumerate(((4.0, -99.0, 26.0, -68.0), (12.0, -72.0, 38.0, -98.0), (24.0, -100.0, 50.0, -66.0), (34.0, -71.0, 62.0, -88.0), (42.0, -96.0, 74.0, -72.0), (50.0, -70.0, 76.0, -80.0), (14.0, -92.0, 48.0, -82.0))):          # the sticks
        root = near(base if j in (0, 2, 4, 6) else rim, P(0.5 * (r + r1), 0.5 * (z + z1)))
        limbs.append(rib(f"Twig{k}_{j}", f"{'Bowl' if j in (0, 2, 4, 6) else 'Rim'}{k}", [root, P(r, z), P(r1, z1)], (1.4, 1.2), 3.4))
    for j, (r, z, r1) in enumerate(((42.0, -40.0, 40.0), (49.0, -41.0, 51.0))):          # long bare legs
        limbs.append(shape(f"Stride{k}_{j}", low, [P(r - 1.5, z), P(r - 0.9, z - 14.0), P(r1 - 0.9, -72.0), P(r1 + 0.9, -72.0), P(r + 1.3, z - 14.0), P(r + 1.9, z)], (1.2, 1.1), 3.0))
        K.splay(limbs[-1], a, 5.0 - 10.0 * j)
    chick = shape(f"Chick{k}", rim, [P(9.0, -73.0), P(8.6, -65.0), P(7.0, -61.0), P(4.4, -49.0), P(9.0, -58.0), P(9.6, -47.0), P(12.0, -57.0), P(15.6, -62.0), P(14.0, -67.0), P(17.0, -73.0)], (1.4, 1.2), 2.4, sway=BOW)          # hungry
    limbs.append(chick)
    prisms += K.plates(back, (0.52, 0.64, 0.76, 0.88), (0.6, 2.0, 4.4)) + K.plates(base, (0.40, 0.70), (0.6, 2.2, 4.8))
for k in range(N):
    for part in (f"Sail{k}", f"Stride{k}_0", f"Stride{k}_1", f"Chick{k}"):
        K.fill(part, limbs, membranes, prisms)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebChick{k}Chick{k}In"], 0.7)
    K.round_out(membranes, [f"WebSail{k}Sail{k}In"], 1.3)
    K.round_out(membranes, [f"WebRim{k}Bowl{k}"], 1.5)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Sail{k}", "Chick{k}"] + [f"Twig{{k}}_{j}" for j in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "the same roof, every spring.", grow=[("stream", "Sail{k}", 0.55, (0.8, 0.0, -0.6), 22.0)]),
    "Charge": K.form(limbs, N, "a rattle, like sticks on a fence.", grow=[("blade", "Upper{k}", 0.40, (0.3, 0.3, 1.0), 12.0)], thorns=["Rim{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more sticks.", grow=[("prop", "Bowl{k}", 0.55, (0.3, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "Africa, and back.", grow=[("thread", "Upper{k}", 0.60, (0.7, 0.0, 1.0), 30.0)]),
}


SPEC = {
    "species": "Ciconia",
    "premise": "Two tall birds on one enormous heap of sticks, rattling their bills because the other one is home. It is for coming back to.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ciconia ciconia (white stork)", "kept": ["the great nest of sticks", "bill to bill", "dark wings, long bare legs"],
              "changed": ["a pair, the heart where the bills meet"], "vessel": "Manta"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.8, "feel": "A whole home, taking off. It takes its time and then it glides."},
}
