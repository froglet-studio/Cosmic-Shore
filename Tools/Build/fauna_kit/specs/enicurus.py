"""The Enicurus: the bird that walks up waterfalls.

THE REAL ANIMAL (Enicurus leschenaulti, the white-crowned forktail): it lives on the stones of forest torrents from the Himalaya to Java, picking larvae from under the falling water, and it never stops fanning its long forked tail, which is stepped in black and white like a ladder.

THE HYPERSEA'S: N = 2, one bird seen from above: a white crown on a dark head, a plain black back, one broad white bar down each wing, a white rump, and a very long dark forked tail with white steps and white tips.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): flick, flick, and up the wet rock.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


def shape(name, parent, points, girth=(1.4, 1.1), step=1.7):
    """One closed outline, rooted on its parent where its first point falls. K.fill makes it solid afterwards."""
    root = near(parent, points[0])
    return rib(name, parent["name"], [root] + points[1:] + [root], girth, step)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a, 9.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.2, -5.0), P(4.4, -8.0), P(6.6, -13.0), P(6.4, -18.0), P(6.0, -22.0), P(8.4, -28.0), P(9.8, -35.0), P(9.0, -42.0), P(6.0, -49.0), P(3.0, -54.0), P(0.6, -55.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.0, -26.6)), P(15.0, -21.0), P(25.0, -19.0), P(35.0, -22.0), P(44.0, -29.0), P(50.0, -38.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.0, -40.0)), P(17.0, -44.0), P(28.0, -45.0), P(39.0, -43.0), P(49.0, -39.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -6.0), P(3.8, -8.6), P(5.2, -12.6), P(4.4, -16.6), P(0.6, -18.0)]))
    limbs.append(shape(f"Dome{k}", front, [P(17.0, -21.6), P(23.0, -20.6), P(25.0, -30.0), P(24.0, -39.0), P(17.0, -42.0), P(18.6, -31.0)]))
    limbs.append(shape(f"Band{k}", core, [P(0.6, -44.0), P(5.0, -43.6), P(5.6, -47.0), P(2.6, -51.6), P(0.6, -52.4)]))
    limbs.append(shape(f"Stepa{k}", core, [P(3.4, -60.0), P(7.4, -62.0), P(8.4, -67.0), P(4.6, -65.6)]))
    limbs.append(shape(f"Stepb{k}", core, [P(4.8, -74.0), P(10.6, -76.0), P(11.8, -81.4), P(7.0, -80.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(3.0, -54.0)), P(9.5, -78.4), P(16.0, -104.0)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(10.2, -90.0), P(14.0, -91.0), P(17.0, -103.0), P(15.0, -106.0), P(12.4, -100.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Band{k}", f"Stepa{k}", f"Stepb{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flick, flick, gone up the wall.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two on one stone.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "asleep behind the falls.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole ladder, fanned.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Enicurus",
    "premise": "A black and white bird that hunts behind waterfalls and fans a tail like a ladder.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Enicurus leschenaulti (white-crowned forktail)", "kept": ["a long forked tail in black and white steps", "a white bar down each wing", "a white crown on a black head and back"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.35, "feel": "Flick, flick, up the wet rock."},
}
