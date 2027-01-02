"""The Aepyceros: it went over, not round.

THE REAL ANIMAL (Aepyceros melampus, the impala): it leaps ten metres along and three metres up, over bushes, over other impalas, and sometimes over nothing. The herd explodes in every direction at once so that a cat cannot
choose. It has its own small comb of teeth for grooming, and does its neighbour's neck, ten strokes each, in turns.

THE HYPERSEA'S: N = 2, one ram from in front: two long thin horns that sweep out, back in and up like a lyre, big pale ears with black tips, a pale narrow face with a dark patch on the brow, a white eyebrow, a
white throat, a slim pale body and long legs.

PRISMS: 4 on each side of the body (8) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it leaps over nothing at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.4), P(5.0, 0.4), P(9.0, -3.0), P(9.6, -9.0), P(7.4, -16.0), P(5.2, -23.0), P(4.8, -28.0), P(2.6, -31.6)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    inner = rib(f"Rim{k}", core["name"], [P(0.5, -0.8), P(1.0, -3.0), P(2.8, -5.6), P(2.6, -9.0), P(0.9, -12.0), P(0.8, -18.0), P(0.8, -24.0), P(0.9, -28.0)], (1.3, 1.1), 1.8, sway=BOB)
    limbs.append(inner)
    membranes.append(K.web(head, inner, 2, every=1.4))
    horn = shape(f"Horn{k}", head, [near(head, P(2.6, 0.2)), P(5.0, 4.0), P(12.0, 8.4), P(14.6, 13.0), P(11.6, 18.0), P(10.6, 25.6), P(13.6, 18.6), P(17.6, 13.0), P(14.6, 6.4), P(8.0, 2.4), near(head, P(5.6, 0.0))], (1.8, 1.5), 1.8, sway=BOB)
    limbs.append(horn)
    ear = shape(f"HornB{k}", head, [near(head, P(8.6, -2.6)), P(14.0, 0.6), P(20.0, 0.6), P(26.0, -4.4), P(17.0, -6.6), near(head, P(9.6, -6.4))], (1.8, 1.5), 1.7, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 6.4, -8.6, 1.5, a, (1.8, 1.8), step=0.6))
    nose = shape(f"Nose{k}", core, [P(0.4, -28.6), P(2.0, -29.4), P(1.2, -31.6), P(0.4, -32.4)], (1.4, 1.1), 1.1, sway=BOB)
    limbs.append(nose)
    neck = shape(f"Cheek{k}", core, [P(0.5, -35.0), P(5.6, -34.0), P(7.0, -42.0), P(9.0, -49.0), P(5.0, -51.6), P(0.5, -52.6)], (1.7, 1.4), 1.8)
    limbs.append(neck)
    body = rib(f"Side{k}", f"Cheek{k}", [near(neck, P(8.0, -47.0)), P(12.0, -50.0), P(14.4, -56.0), P(14.0, -64.0), P(12.6, -71.0), P(8.0, -75.0), P(0.8, -76.0)], (1.9, 1.6), 2.2)
    mid = rib(f"Dome{k}", core["name"], [P(0.5, -55.0), P(0.8, -58.0), P(0.8, -62.0), P(0.8, -66.0), P(0.8, -70.0), P(0.8, -73.0), P(0.5, -75.6)], (1.4, 1.2), 2.2)
    limbs += [body, mid]
    membranes.append(K.web(body, mid, 2, every=1.8))
    leg = shape(f"Fore{k}", body, [near(body, P(6.6, -75.4)), P(8.0, -88.0), P(7.0, -98.0), P(7.6, -104.0), P(11.0, -104.0), P(10.6, -98.0), P(12.0, -88.0), near(body, P(12.0, -72.0))], (1.7, 1.4), 1.9)
    limbs.append(leg)
    prisms += K.plates(body, (0.26, 0.40, 0.54, 0.68), (0.5, 1.5, 2.8)) + K.plates(leg, (0.26, 0.70), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Horn{k}", f"HornB{k}", f"Nose{k}", f"Cheek{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it leaps over nothing at all.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two curved points.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the whole herd, every way at once.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "higher.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Aepyceros",
    "premise": "A slim pale antelope with horns bent like a lyre. It jumps over things. When there are no things, it jumps anyway, to stay in practice.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 25.8,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Aepyceros melampus (impala ram)", "kept": ["long thin horns bent like a lyre", "a dark patch on a pale brow", "a slim body on long legs"],
              "changed": ["the heart between its horns", "one antelope made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.25, "feel": "Up. Up again. Why not."},
}
