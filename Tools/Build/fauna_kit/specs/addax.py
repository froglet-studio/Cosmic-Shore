"""The Addax: it has never needed a drink.

THE REAL ANIMAL (Addax nasomaculatus, the addax of the Sahara): it lives where there is nothing to drink, on the water in the plants it eats
and the dew on them. Its hooves are splayed wide so as not to sink into the sand, and its coat is brown in winter and turns nearly
white in summer. There may be fewer than a hundred left in the wild; several thousand live in parks and are being taken back.

THE HYPERSEA'S: N = 2, one antelope from in front: two long horns that wind out, in and out again, a dark tuft of hair on the brow, a white cross
over the nose, a white muzzle, long ears held out, a broad white chest and body, and two pale legs on wide splayed hooves.

PRISMS: 1 on each ear (2) + 4 down each flank (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it turns its back to the wind.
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Pad{k}", None, [P(0.4, 1.6), P(5.0, 1.0), P(9.0, -3.0), P(10.4, -10.0), P(9.0, -18.0), P(7.0, -26.0), P(6.4, -31.0)], (2.0, 1.7), 2.2, sway=BOB)
    limbs.append(face)
    mid = [(4.6, 1.2), (9.0, 5.4), (14.0, 8.0), (16.0, 11.0), (14.4, 14.0), (14.6, 17.0), (18.0, 19.4), (22.0, 21.4), (23.6, 23.6)]
    wid = [2.2, 2.2, 2.0, 1.9, 1.7, 1.5, 1.2, 0.8, 0.3]
    L, R = [], []
    for j, (r, z) in enumerate(mid):
        q0, q1 = mid[max(0, j - 1)], mid[min(len(mid) - 1, j + 1)]
        dr, dz = q1[0] - q0[0], q1[1] - q0[1]
        n = m.hypot(dr, dz); w = wid[j]
        L.append(P(max(0.5, r - dz / n * w), z + dr / n * w)); R.append(P(r + dz / n * w, z - dr / n * w))
    hl = rib(f"Horn{k}", f"Pad{k}", [near(face, P(3.6, 1.2))] + L, (2.0, 1.4), 2.0, sway=BOB)
    hr = rib(f"HornB{k}", f"Pad{k}", [near(face, P(6.6, -0.8))] + R, (2.0, 1.4), 2.0, sway=BOB)
    limbs += [hl, hr]
    membranes.append(K.web(hl, hr, 2, every=1.6))
    ear = shape(f"Cheek{k}", face, [near(face, P(9.4, -4.0)), P(17.0, -1.6), P(25.0, -2.4), P(29.0, -5.0), P(24.0, -8.4), P(16.0, -9.0), near(face, P(10.2, -8.0))], (1.8, 1.5), 2.0, sway=BOB)
    limbs.append(ear)
    cross = shape(f"Bead{k}", core, [P(0.4, -14.0), P(3.0, -12.6), P(7.6, -9.6), P(8.8, -11.4), P(5.0, -17.0), P(7.0, -22.6), P(5.4, -24.0), P(2.6, -20.6), P(0.4, -19.8)], (2.0, 1.6), 1.6, sway=BOB)
    limbs.append(cross)
    limbs.append(ring(f"Lamp{k}", face, 7.8, -14.4, 1.4, a, (2.0, 2.0), step=0.7))
    muzzle = shape(f"Dome{k}", core, [P(0.4, -28.0), P(3.0, -28.4), P(6.6, -30.6), P(6.0, -34.6), P(3.4, -36.6), P(0.4, -37.0)], (2.0, 1.6), 1.7, sway=BOB)
    limbs.append(muzzle)
    side = rib(f"Side{k}", f"Pad{k}", [near(face, P(9.6, -16.0)), P(12.0, -21.0), P(14.0, -30.0), P(20.0, -38.0), P(25.0, -48.0), P(25.0, -60.0), P(20.0, -69.0), P(10.0, -72.0), P(0.5, -73.0)], (2.2, 1.8), 2.8)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(face, P(9.0, -20.0)), P(9.6, -25.0), P(9.4, -33.0), P(7.0, -38.4), P(2.0, -40.0), P(0.8, -48.0), P(0.8, -58.0), P(0.8, -66.0), P(0.5, -72.0)], (1.6, 1.3), 2.8)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.2))
    leg = shape(f"Fore{k}", core, [P(8.0, -73.0), P(15.0, -72.0), P(13.6, -82.0), P(13.0, -91.0), P(17.6, -98.0), P(12.0, -96.4), P(6.4, -98.0), P(9.6, -91.0), P(9.0, -82.0)], (2.0, 1.6), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.44,), (0.5, 1.4, 2.8)) + K.plates(side, (0.30, 0.42, 0.54, 0.66), (0.6, 1.8, 3.4)) + K.plates(leg, (0.32,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Cheek{k}", f"Bead{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Bead{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it turns its back to the wind.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "horns down.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands in its own shade.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "horns wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Addax",
    "premise": "A white antelope with long winding horns and a cross on its nose. It has never needed a drink, and has not noticed that this is impressive.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Addax nasomaculatus (addax)", "kept": ["long winding horns", "a white cross over the nose", "a pale body on wide hooves"],
              "changed": ["the heart on its brow", "one antelope made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.7, "feel": "A steady walk that never gets tired."},
}
