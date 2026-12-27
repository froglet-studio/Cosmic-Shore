"""The Damaliscus: the white stripe comes first.

THE REAL ANIMAL (Damaliscus pygargus, the bontebok): by 1931 about seventeen were left. Farmers put them in a field behind a fence they could not be bothered to jump, and
every bontebok alive now comes from those. They stand in rows with their heads down, all facing the sun.

THE HYPERSEA'S: N = 2, one bontebok from in front: a long dark face with a brilliant white blaze from the horns to the nose, pinched between the eyes,
two ringed horns that lean out and then up, narrow ears out to the sides, a dark neck and flanks, and a white belly and white lower legs
like long socks.

PRISMS: 1 on each ear (2) + 3 on each flank (6) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): head down, then all at once up.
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
    blaze = shape(f"Pad{k}", core, [P(0.4, 2.4), P(3.4, 1.6), P(3.8, -4.0), P(1.3, -9.4), P(4.4, -14.0), P(5.6, -21.0), P(5.4, -29.0), P(3.6, -33.0), P(0.4, -33.6)], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(blaze)
    skull = rib(f"Mask{k}", None, [P(0.4, 2.8), P(6.0, 2.4), P(9.6, -2.0), P(9.6, -9.0), P(8.0, -17.0), P(7.6, -26.0), P(8.4, -32.0), P(5.6, -37.6), P(0.5, -39.0)], (2.4, 2.0), 2.2, sway=BOB)
    limbs.append(skull)
    limbs.append(ring(f"Lamp{k}", skull, 6.8, -8.4, 1.3, a, (2.0, 2.0), step=0.7))
    horn = shape(f"Horn{k}", skull, [near(skull, P(2.4, 2.8)), P(4.0, 9.0), P(9.0, 14.0), P(12.4, 19.0), P(11.0, 24.6), P(15.6, 20.0), P(14.0, 12.6), P(8.6, 6.0), near(skull, P(6.6, 2.0))], (1.9, 1.5), 1.9, sway=BOB)
    limbs.append(horn)
    ear = shape(f"Neck{k}", skull, [near(skull, P(8.8, -1.0)), P(15.0, 0.6), P(23.0, 0.0), P(28.0, -4.0), P(20.0, -5.6), near(skull, P(9.6, -4.6))], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(ear)
    side = rib(f"Side{k}", f"Mask{k}", [near(skull, P(7.8, -20.0)), P(12.0, -34.0), P(15.0, -44.0), P(22.0, -52.0), P(24.0, -62.0), P(21.0, -72.0)], (2.4, 2.0), 2.4)
    limbs.append(side)
    belly = shape(f"Dome{k}", core, [P(0.5, -62.0), P(6.0, -64.0), P(11.0, -70.0), P(14.0, -76.0), P(6.0, -78.0), P(0.5, -78.6)], (1.9, 1.5), 2.2)
    limbs.append(belly)
    leg = shape(f"Fore{k}", side, [near(side, P(21.0, -71.6)), P(19.4, -80.0), P(16.6, -90.0), P(16.4, -101.0), P(18.0, -107.0), P(13.4, -110.0), P(9.6, -106.0), P(11.0, -99.0), P(10.6, -89.0), P(11.6, -80.0), P(16.0, -74.0)], (1.9, 1.5), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.62,), (0.5, 1.4, 2.6)) + K.plates(side, (0.50, 0.66, 0.82), (0.6, 1.8, 3.2)) + K.plates(leg, (0.20, 0.36), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Pad{k}"]

K.stout_all(["Side#", "Neck#", "Mask#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "head down, then all at once up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "horns first, politely.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands and faces the sun.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Damaliscus",
    "premise": "A dark antelope with a white stripe down its face, as if it walked into a freshly painted post. There were seventeen of them once. They stood behind a fence and waited.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Damaliscus pygargus (bontebok)", "kept": ["a white blaze down a dark face", "ringed horns leaning out", "white socks"],
              "changed": ["the heart on its brow", "one antelope made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.4, "feel": "A long run in a straight row."},
}
