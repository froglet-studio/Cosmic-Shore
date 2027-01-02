"""The Poephagus: a coat with a yak in it.

THE REAL ANIMAL (Bos mutus, once Poephagus): the yak of the Tibetan plateau. It lives higher than any other large animal, on
three times as much blood as a cow of its size, and its hair hangs from its sides like a curtain, almost to the snow. It does
not low. It grunts. In a storm it stands with its back to the wind and waits, for days if need be.

THE HYPERSEA'S: N = 2, one yak from in front: horns out and up like a lyre, a woolly fringe between them, and a skirt of long
locks all the way down to its hooves.

PRISMS: 1 on each horn (2) + 1 on each cheek (2) + 4 down each side of the skirt (8) + 1 sting = 13.
MOTION (science): the skirt swings. The yak does not.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 76.0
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


WAFT = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.6}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.6), P(11.0, -2.0), P(12.0, -10.0), P(9.6, -20.0), P(8.0, -28.0), P(9.6, -33.0), P(7.0, -38.0), P(0.5, -39.0)], (2.0, 1.7), 2.8, sway=BOB)
    limbs.append(head)
    horn = shape(f"Reach{k}", head, [P(9.0, -0.6), P(18.0, -3.0), P(27.0, -1.0), P(31.6, 6.0), P(30.0, 14.0), P(25.0, 18.6), P(33.0, 15.6), P(37.0, 6.0), P(33.0, -5.0), P(22.0, -9.6), P(11.0, -7.4)], (1.9, 1.5), 2.8, sway=BOB)
    limbs.append(horn)
    limbs.append(ring(f"Lamp{k}", head, 7.8, -13.0, 1.7, a, (1.6, 1.6)))
    limbs.append(ring(f"Nose{k}", head, 4.2, -33.0, 1.5, a, (1.7, 1.7)))
    ear = shape(f"Ear{k}", head, [P(11.0, -8.6), P(18.0, -12.0), P(24.0, -13.6), P(23.0, -18.0), P(16.0, -18.0), P(11.0, -14.6)], (1.6, 1.3), 2.4)
    limbs.append(ear)
    K.splay(ear, a, -5.0)
    for j, (r, z) in enumerate(((1.6, -9.0), (4.6, -10.4), (7.0, -7.4))):          # the fringe
        limbs.append(rib(f"Fringe{k}_{j}", "Core", [near(core, P(0.0, -1.8)), P(r * 0.7, -2.6), P(r + 0.8, z * 0.6), P(r, z)], (2.4, 1.4), 2.4))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.0)), P(12.0, -19.0), P(22.0, -18.0), P(31.0, -25.0), P(35.0, -38.0), P(36.0, -52.0)], (2.0, 1.6), 3.4)          # the hump, behind
    under = rib(f"Fore{k}", "Core", [near(core, P(0.0, -42.0)), P(8.0, -44.0), P(18.0, -48.0), P(35.0, -53.0)], (1.6, 1.3), 3.4)
    limbs += [side, under]
    membranes.append(K.web(side, under, 4, every=3.8))
    for j in range(7):          # the skirt: long locks
        r = 3.0 + 5.2 * j
        z0 = -41.0 - 1.5 * j
        z1 = -72.0 - (3.4 if j % 2 else 0.0) + 0.3 * j
        lock = shape(f"Lock{k}_{j}", under, [P(max(0.6, r - 2.5), z0), P(max(0.6, r - 2.3), (z0 + z1) / 2), P(r + 0.6, z1), P(r + 2.9, (z0 + z1) / 2), P(r + 2.5, z0)], (1.6, 1.2), 5.0, sway=WAFT)
        limbs.append(lock)
        if j in (1, 3, 5, 6):
            prisms += K.plates(lock, (0.36,), (0.6, 2.0, 4.4))
    limbs.append(shape(f"Tread{k}", under, [P(12.0, -70.0), P(20.0, -70.0), P(21.6, -81.0), P(10.6, -81.0)], (1.7, 1.4), 3.0))
    prisms += K.plates(horn, (0.72,), (0.6, 2.0, 4.0)) + K.plates(head, (0.50,), (0.6, 2.0, 4.0))
membranes += [K.web("Pad0", "Pad1", 5, every=3.0)]
for k in range(N):
    for part in [f"Reach{k}", f"Ear{k}", f"Tread{k}"] + [f"Lock{k}_{j}" for j in range(7)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1", "WebSide0Fore0", "WebSide1Fore1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Reach{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the skirt swings.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both points.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "for days, if need be.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer coat.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Poephagus",
    "premise": "A very large animal in a coat that reaches the ground, with horns like a lyre and a fringe over its eyes. It is waiting for the weather to finish.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 18.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bos mutus (yak)", "kept": ["horns out and up like a lyre", "a skirt of long hair to its hooves", "a woolly fringe"],
              "changed": ["the heart between the horns", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 3.0, "feel": "A wall of hair, coming downhill."},
}
