"""The Sula: two boobies, showing each other their feet.

THE REAL ANIMAL (Sula nebouxii): the blue-footed booby. The feet are blue because of what it eats, and they fade in two
days if it eats badly, so a bird that is choosing looks at the feet first. He lifts one, puts it down, lifts the other.
Then he points his bill, his tail and both wings at the sky. She does it back. The name is from bobo, a fool, for this.

THE HYPERSEA'S: N = 2, a bird to each side, side on, bill to bill over the heart: a stout dagger of a bill, a long neck,
a boat of a body with the wing tips lifted behind, and two feet as big as the head, one of them in the air.

PRISMS: 4 along each back (8) + 1 on each foot (4) + 1 sting = 13.
MOTION (science): one foot up, down; the other up, down.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
STEP = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.3}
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
    back = rib(f"Upper{k}", None, [P(0.3, -1.8), P(9.0, 1.4), P(16.0, 5.0), P(22.0, 5.4), P(27.0, 1.0), P(28.6, -7.0), P(31.0, -14.0), P(39.0, -19.0), P(50.0, -25.0), P(62.0, -32.0), P(80.0, -36.0)], (1.9, 1.4), 3.0)
    belly = rib(f"Lower{k}", f"Upper{k}", [near(back, P(0.4, -1.8)), P(9.0, -3.6), P(15.0, -4.6), P(18.0, -10.0), P(18.0, -20.0), P(19.0, -31.0), P(25.0, -42.0), P(36.0, -48.0), P(48.0, -47.0), P(60.0, -41.0), P(80.0, -36.0)], (1.7, 1.4), 3.0)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=2.6))
    ring = [P(18.4 + 1.5 * math.cos(t * math.pi / 3), 0.6 + 1.5 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Upper{k}", [near(back, ring[1])] + ring[1:] + ring[1:2], (1.0, 1.0), 1.4))
    for j, name in enumerate(("Sail", "SailFar")):
        limbs.append(shape(f"{name}{k}", back, [P(35.0, -17.0), P(41.0, -11.0), P(54.0, -9.0), P(68.0, 0.0), P(82.0, 13.0), P(74.0, -7.0), P(62.0, -22.0), P(48.0, -31.0), P(38.0, -30.0)], (1.6, 1.2), 3.4))
        K.splay(limbs[-1], a, 17.0 - 34.0 * j, 0.7)          # the wing, its tip in the air
    limbs.append(shape(f"Stride{k}_0", belly, [P(38.0, -48.0), P(38.4, -62.0), P(25.0, -70.0), P(20.0, -76.0), P(30.0, -75.4), P(35.0, -80.0), P(40.0, -76.0), P(50.0, -78.0), P(46.0, -70.0), P(43.0, -62.0), P(43.0, -48.0)], (1.5, 1.4), 2.8))
    K.splay(limbs[-1], a, 6.0)
    limbs.append(shape(f"Stride{k}_1", belly, [P(26.0, -43.0), P(17.0, -49.0), P(10.0, -42.0), P(3.0, -39.0), P(5.6, -47.0), P(2.6, -55.0), P(9.0, -56.0), P(12.0, -64.0), P(18.6, -56.0), P(31.0, -46.6)], (1.5, 1.4), 2.8, sway=STEP))
    K.splay(limbs[-1], a, -6.0)          # the one it is showing you
    for j, (parent, start, tips) in enumerate(((0, (40.6, -62.0), ((22.0, -74.6), (35.0, -78.6), (48.0, -76.6))), (1, (17.0, -52.6), ((4.6, -40.6), (4.6, -54.4), (12.0, -62.4))))):          # toes, with the web between
        for q, tip in enumerate(tips):
            limbs.append(rib(f"Toe{k}_{3 * j + q}", f"Stride{k}_{parent}", [near(K.find(limbs, f"Stride{k}_{parent}"), P(*start)), P(0.5 * (start[0] + tip[0]), 0.5 * (start[1] + tip[1])), P(*tip)], (1.5, 1.0), 3.0, **({"sway": STEP} if j else {})))
    prisms += K.plates(back, (0.42, 0.54, 0.66, 0.78), (0.6, 2.0, 4.4)) + K.plates(K.find(limbs, f"Stride{k}_0"), (0.52,), (0.6, 1.8, 3.8)) + K.plates(K.find(limbs, f"Stride{k}_1"), (0.52,), (0.6, 1.8, 3.8))
for k in range(N):
    for part in (f"Sail{k}", f"SailFar{k}", f"Stride{k}_0", f"Stride{k}_1"):
        K.fill(part, limbs, membranes, prisms)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}"], 0.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Sail{k}", "SailFar{k}"] + [f"Toe{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "left, right, left.", grow=[("stream", "Sail{k}", 0.45, (0.8, 0.0, -0.6), 22.0)]),
    "Charge": K.form(limbs, N, "a spear, into the sea.", grow=[("blade", "Upper{k}", 0.55, (0.4, 0.3, 1.0), 13.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "very good feet.", grow=[("prop", "Lower{k}", 0.62, (0.4, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "bill, tail and wings to the sky.", grow=[("thread", "Sail{k}", 0.40, (0.7, 0.0, 1.0), 26.0)]),
}


SPEC = {
    "species": "Sula",
    "premise": "Two birds bill to bill, each holding up one enormous foot for the other to admire. It is for showing off.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sula nebouxii (blue-footed booby)", "kept": ["the feet, as big as the head", "one foot in the air", "a dagger of a bill"],
              "changed": ["a pair, joined at the bill round the heart"], "vessel": "Manta"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Two proud steps, then it folds up and drops like a spear."},
}
