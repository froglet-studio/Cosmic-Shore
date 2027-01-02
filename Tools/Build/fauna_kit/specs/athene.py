"""The Athene: two owls on the doorstep.

THE REAL ANIMAL (Athene cunicularia): the burrowing owl. There are no trees where it lives, so it nests down a hole that
something else dug, and stands outside it all day on long bare legs, bobbing, with an expression of great disapproval. It
puts dung round the door, and eats the beetles that come for it.

THE HYPERSEA'S: N = 2, an owl to each side, facing you, cheek to cheek at the heart: two huge round eyes under a white
frown, a barred breast, long thin legs, and under them the mound with its dark door.

PRISMS: 5 down each outer side (10) + 1 on the mound to each side (2) + 1 sting = 13.
MOTION (science): one bobs; the other bobs; both stare.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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
    turn = [math.pi - q * math.pi / 5 for q in range(11)]
    hood = [P(16.8 + 16.0 * math.cos(u), -3.6 + 13.4 * math.sin(u)) for u in turn]
    face = [P(16.8 + x, -3.8 + z) for x, z in ((-12.2, 0.4), (-10.4, 6.0), (-5.6, 7.4), (0.0, 1.6), (5.6, 7.4), (10.4, 6.0), (12.2, 0.4), (9.4, -6.0), (3.4, -9.4), (-3.4, -9.4), (-9.4, -6.0))]          # a dark face, and the frown that comes down between the eyes
    ruff = rib(f"Ruff{k}", "Core", [near(core, P(0.0, -3.0))] + hood, (1.9, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", f"Ruff{k}", [near(ruff, hood[0])] + face + face[:1], (1.7, 1.5), 2.2, sway=BOB)
    limbs += [ruff, mask]
    membranes.append(K.web(ruff, mask, 3, every=2.6))
    out = rib(f"Upper{k}", f"Ruff{k}", [near(ruff, P(31.0, -11.0)), P(35.0, -19.0), P(38.6, -30.0), P(38.6, -41.0), P(34.0, -52.0), P(26.0, -58.0)], (1.9, 1.5), 3.4, sway=BOB)
    inn = rib(f"Lower{k}", f"Ruff{k}", [near(ruff, P(3.0, -10.0)), P(3.6, -20.0), P(4.0, -31.0), P(7.0, -43.0), P(14.0, -53.0), P(26.0, -58.0)], (1.8, 1.4), 3.4, sway=BOB)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 3, every=2.8))
    for j, r in enumerate((10.4, 23.2)):          # the eyes: a bright ring, a dark pupil
        limbs.append(ring(f"Lamp{k}_{j}", mask, r, -3.6, 4.6, a, (1.6, 1.6)))
        limbs.append(ring(f"Iris{k}_{j}", limbs[-1], r, -3.6, 1.9, a, (1.4, 1.4)))
        membranes.append(K.web(limbs[-2], limbs[-1], 2, every=2.0))
    limbs.append(shape(f"Tongs{k}", mask, [P(14.8, -4.0), P(16.8, -2.6), P(18.8, -4.0), P(16.8, -11.6)], (1.5, 1.3), 1.8))
    for j, z in enumerate((-22.0, -29.0, -36.0, -43.0)):          # the bars of the breast
        limbs.append(rib(f"Bar{k}_{j}", f"Lower{k}", [near(inn, P(6.0, z)), P(13.0, z - 3.0), P(20.0, z), P(27.0, z - 3.0), P(31.0, z)], (1.5, 1.3), 3.6))
    limbs.append(shape(f"Sail{k}", out, [P(31.6, -17.0), P(38.0, -25.0), P(42.0, -38.0), P(39.0, -54.0), P(35.0, -44.0), P(33.0, -30.0)], (1.4, 1.2), 3.0))
    top = rib(f"Mound{k}", "Core", [near(core, P(0.0, -80.0)), P(8.0, -78.6), P(20.0, -78.0), P(34.0, -78.0), P(48.0, -82.0), P(62.0, -94.0)], (1.9, 1.5), 4.4)
    low = rib(f"MoundIn{k}", "Core", [near(core, P(0.0, -85.0)), P(6.0, -87.0), P(9.6, -93.0), P(10.0, -99.0), P(34.0, -100.0), P(62.0, -96.0)], (1.7, 1.4), 4.4)          # round the door
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=3.0))
    for j, r in enumerate((15.0, 27.0)):          # long bare legs, and toes
        limbs.append(shape(f"Stride{k}_{j}", inn, [P(r - 3.0, -54.0), P(r - 1.6, -70.0), P(r - 5.6, -77.6), P(r, -75.6), P(r + 5.6, -77.6), P(r + 1.6, -70.0), P(r + 3.0, -55.0)], (1.4, 1.2), 2.6))
    prisms += K.plates(out, (0.12, 0.29, 0.46, 0.63, 0.80), (0.6, 2.0, 4.4)) + K.plates(top, (0.72,), (0.6, 2.0, 4.6))
for k in range(N):
    for part in [f"Tongs{k}", f"Sail{k}", f"Stride{k}_0", f"Stride{k}_1"]:
        K.fill(part, limbs, membranes, prisms)
for k in range(N):
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebMound{k}MoundIn{k}"], 0.75)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = [f"{w}{{k}}_{j}" for w in ("Lamp", "Iris") for j in range(2)] + [f"Bar{{k}}_{j}" for j in range(4)] + ["Sail{k}"]
FORMS = {
    "Time": K.form(limbs, N, "up, down, up, stare.", grow=[("stream", "Upper{k}", 0.92, (0.8, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "a hiss like a rattlesnake, from down the hole.", grow=[("blade", "Upper{k}", 0.34, (0.6, 0.3, 1.0), 13.0)], thorns=["Mound{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the whole family is in there.", grow=[("prop", "MoundIn{k}", 0.70, (0.3, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "grass to the edge of the sky.", grow=[("thread", "Mound{k}", 0.86, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Athene",
    "premise": "Two owls on long bare legs, cheek to cheek above the door of their hole, frowning at you. It is for keeping the door.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Athene cunicularia (burrowing owl)", "kept": ["two huge eyes under a white frown", "long bare legs", "the mound and its door"],
              "changed": ["a pair cheek to cheek, the heart between them"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 25.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.2, "feel": "Stand, bob, stare. Then all at once."},
}
