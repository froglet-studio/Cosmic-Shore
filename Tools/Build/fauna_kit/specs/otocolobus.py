"""The Otocolobus: not today.

THE REAL ANIMAL (Otocolobus manul): the manul, or Pallas's cat, of the cold steppes of Central Asia. It is the size of a house
cat and has more fur to the inch than any other. Its ears sit low, out at the sides of a wide flat head, so that it can look
over a rock without them being seen. Its pupils are round, not slits. It has the expression of someone who has been woken.

THE HYPERSEA'S: N = 2, one manul from in front, sitting in its coat like an egg in a cosy: the low ears, the flat brow, two
round lamps, two dark bars across each cheek, whiskers, and a thick ringed tail wrapped round the feet.

PRISMS: 1 on each cheek (2) + 4 down each side (8) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): the head sinks behind a rock that is not there, and comes slowly up again.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.8), P(16.0, -0.6), P(23.0, -5.6), P(28.6, -12.0), P(26.6, -15.0), P(32.0, -19.0), P(26.4, -21.6), P(28.0, -26.6), P(18.0, -29.0), P(8.0, -30.6), P(0.5, -31.0)], (2.0, 1.7), 2.6, sway=BOB)          # wider than it is high, with side whiskers
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -8.0), P(0.6, -15.0), P(3.4, -15.0), P(3.0, -17.6), P(1.0, -19.6), P(4.0, -22.6), P(8.6, -21.6), P(5.0, -24.4), P(0.5, -23.4)], (1.6, 1.4), 2.0, sway=BOB)          # down to the nose, then the mouth, which turns down
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.6))
    limbs.append(shape(f"Ear{k}", head, [P(20.0, -3.0), P(27.0, -0.6), P(35.0, -1.6), P(34.0, -7.0), P(29.0, -13.6)], (1.7, 1.4), 2.0))          # low, and out at the side
    limbs.append(ring(f"Lamp{k}", head, 10.6, -9.6, 2.2, a, (1.6, 1.6)))
    limbs.append(rib(f"Brow{k}", f"Pad{k}", [near(head, P(16.0, -2.0)), P(13.0, -5.6), P(8.0, -6.6), P(4.0, -8.6)], (2.0, 1.4), 1.8))
    for j, z in enumerate((-18.6, -20.6, -22.6)):
        limbs.append(rib(f"Whisk{k}_{j}", f"Mask{k}", [near(mask, P(8.0, -21.6)), P(16.0, z), P(26.0, z - 0.6 + j), P(35.0, z - 3.0 + j)], (1.5, 0.8), 2.6))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -28.0)), P(15.0, -28.0), P(22.0, -33.0), P(21.0, -38.0), P(26.6, -42.0), P(25.0, -48.0), P(29.6, -53.0), P(27.0, -58.0), P(29.0, -63.0), P(18.0, -65.6), P(0.5, -66.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    for j, (r0, r1) in enumerate(((0.6, 6.0), (9.0, 16.0), (19.0, 26.0), (29.0, 35.0))):          # the ringed tail, right round the feet
        lift = 0.012 * r0 * r0 * 0.6
        limbs.append(shape(f"Band{k}_{j}", "Core" and side, [P(r0, -69.0 + lift), P(r1, -69.0 + lift * 1.3), P(r1 + 0.8, -74.0 + lift), P(r1 - 0.2, -78.6 + lift * 1.3), P(r0, -79.0 + lift)], (1.7, 1.4), 1.8))
        K.splay(limbs[-1], a, 6.0)
    prisms += K.plates(head, (0.36,), (0.6, 2.0, 4.0)) + K.plates(side, (0.28, 0.40, 0.52, 0.64), (0.6, 2.0, 4.2)) + K.plates(K.find(limbs, f"Band{k}_2"), (0.4,), (0.6, 2.0, 3.8))
membranes += [K.web("Side0", "Side1", 6, every=3.4)]
for k in range(N):
    for part in [f"Ear{k}"] + [f"Band{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.8)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Brow{k}", "Ear{k}", "Whisk{k}_0", "Whisk{k}_1", "Whisk{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "in a while.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it was awake.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a winter coat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the steppe, all of it.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Otocolobus",
    "premise": "A very furry, very wide cat with its ears out at the sides, sitting with its tail round its feet. It would like you to finish whatever this is.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Otocolobus manul (Pallas's cat, manul)", "kept": ["a wide flat head with low ears", "a mouth that turns down", "a ringed tail round the feet"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 2.2, "feel": "Low, wide, and unwilling."},
}
