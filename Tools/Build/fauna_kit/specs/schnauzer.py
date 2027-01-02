"""The Schnauzer: a retired colonel.

THE REAL ANIMAL (Canis familiaris): the schnauzer, a wire-haired ratter of German farmyards, named for its snout. Its beard and
eyebrows are there to keep the rats' teeth off its face. It guarded market carts while the farmer was in the inn.

THE HYPERSEA'S: N = 2, one dog from in front, standing: a long square head, ears folded forward, two enormous eyebrows, a
moustache combed out to both sides and a beard cut straight across.

PRISMS: 1 on each ear (2) + 1 on each eyebrow (2) + 1 on each side of the moustache (2) + 3 down each side (6) + 1 sting = 13.
MOTION (science): the eyebrows go up, one at a time.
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


BEARD = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.4, "pow": 1.6}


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
    skull = shape(f"Pad{k}", core, [P(0.4, 0.8), P(6.0, 0.8), P(11.4, -1.0), P(13.0, -8.0), P(12.4, -17.0), P(10.6, -23.0), P(6.4, -21.0), P(2.0, -19.0), P(0.4, -19.0)], (2.0, 1.7), 2.4)
    limbs.append(skull)
    limbs.append(ring(f"Lamp{k}", skull, 6.8, -14.0, 1.4, a, (1.7, 1.7), step=1.0))
    limbs.append(shape(f"Ear{k}", skull, [P(6.6, 1.0), P(11.0, 7.0), P(17.0, 6.0), P(21.0, -2.0), P(19.6, -10.0), P(14.0, -5.0)], (1.8, 1.4), 2.2))
    for j, pts in enumerate((((1.6, -8.0), (5.0, -7.0), (9.0, -8.0), (15.0, -14.0), (17.6, -18.6), (10.0, -12.8), (5.0, -11.4)),)):          # an eyebrow
        limbs.append(shape(f"Browtuft{k}", skull, [near(skull, P(1.0, -8.0))] + [P(*p) for p in pts], (2.6, 2.0), 1.8))
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -20.6), P(4.4, -20.8), P(4.4, -24.0), P(2.0, -26.0), P(0.4, -26.4)], (2.4, 2.0), 1.6))
    stache = shape(f"Muzzle{k}", core, [P(0.8, -27.4), P(5.0, -24.6), P(12.0, -24.6), P(18.0, -30.0), P(21.0, -40.0), P(20.0, -50.0), P(15.4, -44.0), P(10.0, -37.0), P(3.0, -31.4)], (2.0, 1.6), 2.4)          # combed to the side
    limbs.append(stache)
    for j, (r, z0) in enumerate(((1.8, -33.0), (5.4, -36.0), (9.0, -39.6), (12.8, -44.0))):          # the beard, cut straight across
        limbs.append(shape(f"Lock{k}_{j}", core, [P(max(0.4, r - 2.0), z0), P(r + 2.0, z0 - 1.4), P(r + 2.2, -52.0), P(r + 1.2, -61.0 + j), P(max(0.4, r - 1.4), -61.0 + j), P(max(0.4, r - 2.2), -50.0)], (1.7, 1.3), 3.0, sway=BEARD))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -63.0)), P(8.0, -63.0), P(16.0, -60.0), P(22.0, -51.0), P(26.0, -57.0), P(27.0, -66.0), P(25.0, -74.0)], (2.0, 1.6), 3.2)
    under = rib(f"Fore{k}", "Core", [near(core, P(0.0, -64.0)), P(4.0, -68.0), P(9.0, -72.0), P(14.0, -74.0), P(18.0, -75.0)], (1.7, 1.4), 3.2)
    limbs += [side, under]
    membranes.append(K.web(side, under, 4, every=3.4))
    limbs.append(shape(f"Stride{k}", side, [near(side, P(25.0, -73.0)), P(25.4, -80.0), P(29.0, -96.0), P(11.0, -96.0), P(14.0, -82.0), P(14.0, -73.0)], (1.8, 1.4), 3.0))
    prisms += K.plates(stache, (0.52,), (0.6, 2.0, 4.0)) + K.plates(side, (0.46, 0.64, 0.82), (0.6, 2.0, 4.0))
    prisms += K.plates(next(x for x in limbs if x["name"] == f"Ear{k}"), (0.60,), (0.6, 2.0, 3.6)) + K.plates(next(x for x in limbs if x["name"] == f"Stride{k}"), (0.30,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in [f"Pad{k}", f"Ear{k}", f"Browtuft{k}", f"Nose{k}", f"Muzzle{k}", f"Stride{k}"] + [f"Lock{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Browtuft{k}"] + [f"Lock{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "one eyebrow.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the other eyebrow.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a longer beard.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "at ease.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Schnauzer",
    "premise": "A square dog with a colonel's moustache, a beard cut straight across and two enormous eyebrows. It has seen your papers. They are not in order.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (schnauzer)", "kept": ["great eyebrows", "a moustache combed to both sides", "a beard cut straight across"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.8, "feel": "Brisk. Inspects."},
}
