"""The Alcelaphus: why, indeed.

THE REAL ANIMAL (Alcelaphus buselaphus, the hartebeest): the face is so long that people who meet it ask what happened. The length holds a
row of grinding teeth for the driest grass and a nose that cools the blood on its way to the brain. It is one of the fastest
antelopes there are, and one of the herd always stands on a termite mound to keep watch while the others eat.

THE HYPERSEA'S: N = 2, one antelope from in front: a very long narrow solid face, two ringed horns that go out, bend up and then back out like
brackets, long pointed ears held out below them, eyes set very high, high shoulders, a slim body, and two thin legs.

PRISMS: 1 on each ear (2) + 4 down each shoulder (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it stands on something and looks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = shape(f"Pad{k}", core, [P(0.4, 3.0), P(4.6, 3.0), P(6.6, -2.0), P(8.0, -9.0), P(6.4, -18.0), P(5.0, -30.0), P(5.6, -40.0), P(5.0, -44.0), P(0.4, -46.0)], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(face)
    limbs.append(ring(f"Lamp{k}", face, 5.8, -9.6, 1.3, a, (1.8, 1.8), step=0.7))
    mid = [(3.4, 3.0), (8.0, 5.0), (14.0, 6.0), (18.6, 8.0), (19.4, 12.0), (17.6, 16.0), (16.0, 19.0), (18.0, 22.4), (22.0, 24.0)]
    wid = [2.6, 2.6, 2.5, 2.3, 2.1, 1.9, 1.6, 1.2, 0.3]
    L, R = [], []
    for j, (r, z) in enumerate(mid):
        q0, q1 = mid[max(0, j - 1)], mid[min(len(mid) - 1, j + 1)]
        dr, dz = q1[0] - q0[0], q1[1] - q0[1]
        n = m.hypot(dr, dz); w = wid[j]
        L.append(P(max(2.0, r - dz / n * w), z + dr / n * w)); R.append(P(r + dz / n * w, z - dr / n * w))
    hl = rib(f"Horn{k}", f"Pad{k}", [near(face, P(4.8, 2.6))] + L, (2.0, 1.4), 2.0, sway=BOB)
    hr = rib(f"HornB{k}", f"Pad{k}", [near(face, P(5.0, 2.0))] + R, (2.0, 1.4), 2.0, sway=BOB)
    limbs += [hl, hr]
    membranes.append(K.web(hl, hr, 2, every=1.6))
    ear = shape(f"Cheek{k}", face, [near(face, P(6.6, -2.4)), P(14.0, -0.6), P(22.0, 0.0), P(29.0, -3.0), P(22.0, -6.4), P(14.0, -7.4), near(face, P(7.6, -6.6))], (1.8, 1.5), 2.0, sway=BOB)
    limbs.append(ear)
    side = rib(f"Side{k}", core["name"], [P(0.5, -49.0), P(6.0, -47.0), P(10.4, -38.0), P(15.0, -31.0), P(22.0, -31.0), P(26.0, -38.0), P(26.0, -49.0), P(22.0, -60.0), P(17.0, -68.0), P(9.0, -72.0), P(0.5, -73.0)], (2.2, 1.8), 2.8)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -49.0), P(0.8, -50.4), P(0.8, -52.0), P(0.8, -54.0), P(0.8, -57.0), P(0.8, -60.0), P(0.8, -63.0), P(0.8, -66.0), P(0.8, -69.0), P(0.8, -71.0), P(0.5, -73.0)], (1.4, 1.2), 2.8)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.2))
    leg = shape(f"Fore{k}", core, [P(6.0, -73.6), P(14.0, -72.0), P(12.4, -82.0), P(11.6, -92.0), P(14.0, -99.0), P(7.0, -99.0), P(8.0, -92.0), P(8.0, -82.0)], (2.0, 1.6), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.62,), (0.5, 1.4, 2.8)) + K.plates(side, (0.30, 0.42, 0.54, 0.66), (0.6, 1.8, 3.4)) + K.plates(leg, (0.32,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Pad{k}", f"Cheek{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Cheek{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it stands on something and looks.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a snort.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands its ground.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Alcelaphus",
    "premise": "An antelope with a face that goes on for longer than you expect, and then a little longer. It has heard the joke.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 24.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alcelaphus buselaphus (hartebeest)", "kept": ["a very long narrow face", "horns bent like brackets", "high shoulders"],
              "changed": ["the heart between its horns", "one antelope made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.7, "feel": "A rocking-horse gallop that is much faster than it looks."},
}
