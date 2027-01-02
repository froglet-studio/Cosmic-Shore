"""The Propithecus: crossing the road.

THE REAL ANIMAL (Propithecus verreauxi): Verreaux's sifaka, a white lemur of the dry forests of Madagascar with a black face
and a dark cap. Its legs are so much longer than its arms that it cannot walk. On the ground it goes sideways, upright, in
great skipping bounds with its arms held out for balance, and it does this with a perfectly straight face.

THE HYPERSEA'S: N = 2, one sifaka in mid bound, seen from in front: a dark face in a white ruff, both arms flung out, both
long legs bent wide, and a very long tail with the sting at the end of it.

PRISMS: 2 on each arm (4) + 2 down each side (4) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): a bound; a landing; a bound.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.2), P(11.0, -0.4), P(15.0, -5.0), P(16.4, -11.0), P(13.0, -17.6), P(7.0, -24.0), P(0.5, -27.0)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.6), P(4.6, -3.0), P(9.4, -4.8), P(11.4, -9.4), P(8.0, -14.6), P(4.6, -20.0), P(0.5, -22.6)], (1.6, 1.4), 2.4, sway=BOB)          # the bare black face
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.6))
    limbs.append(shape(f"Ear{k}", head, [P(12.6, -3.0), P(14.6, -0.6), P(17.4, -0.8), P(18.2, -4.0), P(15.8, -8.0)], (1.6, 1.4), 2.0))
    limbs.append(ring(f"Lamp{k}", mask, 6.4, -8.6, 2.9, a, (1.6, 1.6)))
    limbs.append(ring(f"Iris{k}", mask, 6.4, -8.6, 1.0, a, (1.2, 1.2), step=0.8))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -12.6)), P(1.6, -13.6), P(2.8, -16.6), P(2.0, -19.4), P(0.5, -20.0)], (1.6, 1.3), 1.8))          # the nose
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -25.0)), P(7.0, -25.6), P(10.6, -29.0), P(9.6, -40.0), P(10.6, -50.0), P(13.0, -58.0), P(9.6, -65.0), P(0.5, -67.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(9.0, -26.4), P(20.0, -25.6), P(31.0, -20.0), P(39.0, -11.0), P(46.0, -3.0), P(50.0, -5.0), P(43.0, -15.0), P(34.0, -25.6), P(22.0, -32.0), P(10.4, -34.0)], (1.7, 1.4), 2.8)          # flung out
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    for j, (r0, z0, r1, z1) in enumerate(((45.0, -4.0, 43.6, 5.0), (46.4, -3.4, 48.0, 7.6), (47.8, -3.8, 53.0, 5.6), (49.0, -5.4, 56.0, 0.6))):          # long fingers
        limbs.append(shape(f"Digit{k}_{j}", arm, [P(r0 - 0.6, z0), P(r1 - 0.8, z1 - 0.4), P(r1 + 0.8, z1 - 0.6), P(r0 + 1.0, z0 - 0.8)], (1.3, 1.1), 1.8))
        K.splay(limbs[-1], a, 5.0)
    leg = shape(f"Stride{k}", side, [P(11.6, -50.0), P(24.0, -46.0), P(37.0, -44.0), P(46.0, -47.0), P(46.0, -53.0), P(41.0, -64.0), P(37.0, -76.0), P(36.0, -84.0), P(48.0, -89.0), P(48.6, -93.0), P(35.0, -91.0), P(30.0, -85.0), P(32.0, -75.0), P(36.0, -63.0), P(38.0, -53.0), P(26.0, -56.0), P(13.0, -64.0)], (1.8, 1.4), 2.8)          # the long leg, bent wide
    limbs.append(leg)
    K.splay(leg, a, 6.0)
    limbs.append(rib(f"Brush{k}", "Core", [near(core, P(0.0, -66.0)), P(2.2, -74.0), P(2.2, -88.0), P(2.3, -102.0), P(2.4, -114.0), P(0.5, -121.0)], (1.7, 1.3), 2.8))          # the tail
    prisms += K.plates(arm, (0.16, 0.30), (0.6, 2.0, 4.0)) + K.plates(side, (0.36, 0.52), (0.6, 2.0, 4.2)) + K.plates(leg, (0.16, 0.36), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 5, every=3.4), K.web("Blaze0", "Blaze1", 3, every=2.0), K.web("Brush0", "Brush1", 3, every=2.6)]
for k in range(N):
    for part in [f"Ear{k}", f"Reach{k}", f"Stride{k}"] + [f"Digit{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    membranes.append(K.web(f"Lamp{k}", f"Iris{k}", 2, every=1.6))
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Blaze{k}", "Ear{k}", "Digit{k}_0", "Digit{k}_1", "Digit{k}_2", "Digit{k}_3"]
FORMS = {
    "Time": K.form(limbs, N, "one bound, then another.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a perfectly straight face.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "both feet, at once.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "arms out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Propithecus",
    "premise": "A white creature with a black face, caught in the middle of a sideways leap with its arms out. It has somewhere to be, and this is how it gets there.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Propithecus verreauxi (sifaka)", "kept": ["a dark face in a white ruff", "both arms flung out", "very long legs bent wide"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.6, "feel": "Skips sideways, upright, with dignity."},
}
