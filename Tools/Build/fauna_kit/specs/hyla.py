"""The Hyla: two frogs, shouting.

THE REAL ANIMAL (Hyla arborea): the European tree frog, as long as a thumb. He shuts his mouth and his nose and pushes the
same breath back and forth between his lungs and a balloon of skin under his chin, and it can be heard a mile away. If
the next frog calls, he calls between the other's calls, so that a pond of them ticks like a clock.

THE HYPERSEA'S: N = 2, a frog to each side, side on, sitting up on one lily leaf, face to face, and under each chin a
throat blown up as big as the rest of the head, the two of them touching at the heart.

PRISMS: 4 along each back (8) + 2 under each half of the leaf (4) + 1 sting = 13.
MOTION (science): one balloon fills as the other empties.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
CALL = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.0}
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
    balloon = rib(f"Drum{k}", None, [P(0.4, -1.8), P(0.8, -10.0), P(3.6, -20.0), P(10.6, -27.0), P(20.0, -28.0), P(28.0, -22.0), P(31.0, -11.0), P(24.0, -1.6), P(16.0, 1.6), P(7.0, 2.0), P(0.4, -1.4)], (1.8, 1.6), 2.6, sway=dict(CALL, phase=3.14 * k))
    limbs.append(balloon)
    for j, r in enumerate((8.0, 15.0, 22.0)):          # the skin of it, stretched
        limbs.append(rib(f"Seam{k}_{j}", f"Drum{k}", [near(balloon, P(r, 2.0)), P(r - 3.6 + 2.0 * j, -12.0), near(balloon, P(r + 0.6, -28.0))], (1.0, 1.0), 3.4, sway=dict(CALL, phase=3.14 * k)))
    top = rib(f"Upper{k}", f"Drum{k}", [near(balloon, P(8.0, 2.0)), P(12.0, 6.0), P(20.0, 9.6), P(25.0, 10.0), P(27.0, 15.6), P(33.0, 17.0), P(38.0, 13.0), P(38.6, 7.0), P(46.0, 1.0), P(55.0, -9.0), P(63.0, -23.0), P(69.0, -38.0), P(70.0, -48.0)], (1.9, 1.5), 3.0)
    low = rib(f"Lower{k}", f"Drum{k}", [near(balloon, P(28.0, -4.4)), P(30.0, -11.0), P(32.0, -20.0), P(36.0, -31.0), P(43.0, -41.0), P(54.0, -47.0), P(70.0, -48.0)], (1.7, 1.4), 3.0)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=2.6))
    ring = [P(32.0 + 2.6 * math.cos(t * math.pi / 3), 11.0 + 2.6 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Upper{k}", [near(top, ring[1])] + ring[1:] + ring[1:2], (1.4, 1.4), 1.8))
    limbs.append(shape(f"Reach{k}", low, [P(35.0, -22.0), P(32.0, -32.0), P(33.0, -44.0), P(30.0, -53.0), P(19.0, -56.4), P(20.0, -58.6), P(29.0, -57.6), P(27.0, -60.0), P(35.0, -59.0), P(38.0, -46.0), P(41.0, -36.0)], (1.4, 1.2), 2.6))          # an arm, straight
    limbs.append(shape(f"Stride{k}_0", low, [P(66.0, -45.0), P(56.0, -32.0), P(45.0, -24.0), P(40.0, -26.0), P(42.0, -34.0), P(52.0, -44.0), P(62.0, -53.0)], (1.6, 1.4), 2.8))          # the folded thigh
    limbs.append(shape(f"Stride{k}_1", low, [P(60.0, -45.0), P(63.0, -52.0), P(54.0, -54.0), P(43.0, -57.6), P(43.0, -60.4), P(58.0, -60.4), P(71.0, -59.0), P(73.0, -50.0), P(69.0, -43.0)], (1.4, 1.2), 2.8))
    rim = rib(f"Rim{k}", "Core", [[0, 0, -61.0], P(16.0, -62.0), P(36.0, -62.0), P(58.0, -62.0), P(78.0, -61.0), P(90.0, -57.0)], (1.9, 1.4), 3.4)
    keel = rib(f"RimIn{k}", "Core", [[0, 0, -71.0], P(16.0, -70.0), P(36.0, -68.6), P(58.0, -67.0), P(78.0, -64.0), P(90.0, -57.0)], (1.7, 1.4), 3.4)
    limbs += [rim, keel]
    membranes.append(K.web(rim, keel, 2, every=3.4))
    prisms += K.plates(top, (0.58, 0.70, 0.82, 0.93), (0.6, 2.0, 4.4)) + K.plates(keel, (0.35, 0.70), (0.6, 2.0, 4.6))
for k in range(N):
    for part in (f"Drum{k}", f"Reach{k}", f"Stride{k}_0", f"Stride{k}_1"):
        K.fill(part, limbs, membranes, prisms)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebDrum{k}Drum{k}In"], 0.85)
    K.round_out(membranes, [f"WebStride{k}_0Stride{k}_0In"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}"] + [f"Seam{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "you, me, you, me.", grow=[("stream", "Upper{k}", 0.75, (1.0, 0.0, 0.1), 18.0)]),
    "Charge": K.form(limbs, N, "louder.", grow=[("blade", "Upper{k}", 0.62, (0.6, 0.3, 0.8), 11.0)], thorns=["Rim{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly throat.", grow=[("prop", "RimIn{k}", 0.50, (0.2, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "heard a mile away.", grow=[("thread", "Drum{k}", 0.35, (-0.2, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Hyla",
    "premise": "Two small singers face to face on one leaf, each with a throat blown up like a balloon. It is for being heard.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hyla arborea (European tree frog)", "kept": ["the throat, blown up as big as the head", "sitting up on straight arms", "eyes standing out on top"],
              "changed": ["the two balloons touch at the heart"], "vessel": "Dolphin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.0, "feel": "Fill, and let go. It moves on its own noise."},
}
