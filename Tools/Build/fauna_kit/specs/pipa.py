"""The Pipa: a Surinam toad, flat as a pancake with a pointed head, a star on the tip of every front finger, broad webbed paddles behind, and rows of round pits in its back with a young one in each.

THE REAL ANIMAL (Pipa pipa): the young grow in the skin of the mother's back and climb out as finished toads.
THE HYPERSEA'S: N = 2, seen from above. The TreeFrog clings; this one lies there like a leaf.

PRISMS: 2 on the back rim, 1 on the paddle and 1 on the arm a side, + 1 sting = 9.
MOTION (science): it hangs still, then both paddles push at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

KICK = {"dir": [0.8, 0, 0.6], "amp": 7.0, "waves": 0.2, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 25.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 4.8), P(7.4, 3.4), P(6.0, 7.6), P(3.4, 11.8), P(1.4, 14.6), P(0.3, 15.4)], (1.6, 1.2), 1.6)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.62)[0]] + [P(*q) for q in loop(3.0, 10.0, 0.6, 0.7, 7)], (1.2, 1.2), 0.7)
    side = rib(f"Side{k}", None, [P(2.0, 4.8), P(7.4, 2.6), P(11.6, -2.6), P(14.2, -10.0), P(14.4, -18.0), P(12.2, -26.0), P(7.6, -32.0), P(0.4, -34.6)], (2.0, 1.4), 2.0)
    limbs += [cap, lamp, side]
    arm = rib(f"Arm{k}", f"Side{k}", [K.along(side, 0.16)[0], P(15.0, -1.0), P(19.0, 4.0), P(18.0, 9.6)], (2.0, 1.2), 1.8, sway=FORE)
    limbs.append(arm)
    for j, (r, z) in enumerate(((14.2, 13.6), (16.8, 15.6), (19.8, 15.4), (22.2, 13.0))):          # four thin fingers, each with a star
        limbs.append(rib(f"Digit{k}_{j}", f"Arm{k}", [P(18.0, 9.6), P(r, z)], (0.9, 0.6), 1.8, sway=FORE))
        limbs.append(rib(f"Star{k}_{j}", f"Digit{k}_{j}", [P(r, z), P(r - 1.3, z + 0.7), P(r, z), P(r - 0.3, z + 1.6), P(r, z), P(r + 1.3, z + 0.7)], (0.6, 0.5), 1.3, sway=STILL))
    thigh = rib(f"Thigh{k}", f"Side{k}", [K.along(side, 0.70)[0], P(18.6, -21.0), P(24.6, -23.0), P(21.0, -30.0), P(18.4, -36.0)], (2.8, 1.8), 2.0, sway=KICK)
    limbs.append(thigh)
    ends = ((12.4, -46.6), (16.4, -51.0), (21.2, -52.4), (26.0, -50.4), (29.0, -45.0))
    web = [P(18.4, -36.0)]          # the paddle: a scalloped web from finger to finger
    for j, (r, z) in enumerate(ends):
        web.append(P(r, z))
        if j < 4:
            web.append(P(0.5 * (r + ends[j + 1][0]) * 0.94 + 18.4 * 0.06, 0.5 * (z + ends[j + 1][1]) + 3.0))
    limbs.append(rib(f"Paddle{k}", f"Thigh{k}", web + [P(18.4, -36.0)], (1.3, 0.9), 2.0, sway=STILL))
    for j in (1, 2, 3):
        limbs.append(rib(f"Ray{k}_{j}", f"Thigh{k}", [P(18.4, -36.0), MID(P(18.4, -36.0), P(*ends[j])), P(*ends[j])], (0.8, 0.6), 2.4, sway=STILL))
    for j, (r, z) in enumerate(((3.4, -4.6), (8.4, -7.0), (3.4, -12.0), (8.8, -14.6), (3.4, -19.4), (8.4, -22.0), (3.2, -26.6))):          # the pits in the back
        limbs.append(rib(f"Pit{k}_{j}", "Core", [[0, 0, z - S], P(r - 1.9, z)] + [P(r - 1.9 * math.cos(u * 0.9), z + 1.9 * math.sin(u * 0.9)) for u in range(1, 8)], (0.9, 1.4), 1.7))
    prisms += K.plates(side, (0.46, 0.62), (0.5, 1.8, 3.8)) + K.plates(K.find(limbs, f"Paddle{k}"), (0.44,), (0.5, 1.4, 3.0)) + K.plates(thigh, (0.30,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 24.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Pit{{k}}_{j}" for j in range(7)] + [f"Star{{k}}_{j}" for j in range(4)] + [f"Digit{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "lie still long enough and lunch swims in.", grow=[("stream", "Thigh{k}", 0.7, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "sixty children, and it carried all of them.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Paddle{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pancake with a family.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the pits are empty now. It is quieter.", grow=[("thread", "Arm{k}", 0.6, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Pipa",
    "premise": "It looks like something that was stepped on. There are fourteen small faces in its back, and they are all looking at you.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.8,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Surinam toad (Pipa pipa)", "kept": ["rows of young in pits on its back", "a star on every fingertip", "a flat pointed head", "webbed paddles"],
              "changed": ["no up: two faces the same", "a sting between the paddles"], "vessel": "no hull carries its young"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Still, still, still, and then one shove. Wait for it to open its mouth."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
