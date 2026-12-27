"""The Potbelly: it is mostly folds, and it is happy.

THE REAL ANIMAL (Sus domesticus, the Vietnamese pot-bellied pig, the Lon I): kept in the villages of the Red River delta. The skin
of its face falls into such deep folds that an old pig may not be able to see out, and finds its way by nose alone. Its belly
touches the ground. A pig's nose is one of the best on Earth, and it can be taught to play a simple video game with a stick.

THE HYPERSEA'S: N = 2, one pig from in front: small ears standing up, a brow in three deep folds over little eyes, a short snout
with a big round disc and two nostrils, jowls, and a belly that sags to the ground between two pairs of short trotters.

PRISMS: 1 on each ear (2) + 4 down each side (8) + 1 on each trotter (2) + 1 sting = 13.
MOTION (science): the belly swings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    brow = shape(f"Pad{k}", core, [P(0.5, 1.8), P(9.0, 1.2), P(17.0, -2.4), P(20.0, -7.0), P(12.0, -6.4), P(6.0, -4.4), P(0.5, -4.6)], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(brow)
    ear = shape(f"Horn{k}", brow, [near(brow, P(11.0, 0.4)), P(15.0, 5.0), P(23.0, 9.0), P(31.0, 7.0), P(28.0, -0.6), P(23.0, -4.0), near(brow, P(18.4, -4.6))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    f2 = shape(f"Fold{k}", core, [P(0.5, -7.4), P(6.0, -7.4), P(13.0, -9.6), P(21.0, -10.0), P(24.0, -15.0), P(15.0, -14.6), P(6.6, -11.4), P(0.5, -11.0)], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(f2)
    jowl = shape(f"Jowl{k}", f2, [near(f2, P(23.0, -14.0)), P(28.6, -20.0), P(30.0, -31.0), P(26.0, -42.0), P(17.0, -46.0), P(6.0, -47.0), P(0.6, -46.4), P(0.6, -42.0), P(8.0, -40.4), P(12.6, -36.0), P(14.0, -30.0), P(13.0, -24.0), P(18.0, -19.0), near(f2, P(18.6, -14.8))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(jowl)
    lid = shape(f"Lid{k}", f2, [near(f2, P(15.0, -14.6)), P(15.6, -18.6), P(12.0, -21.0), P(8.0, -19.4), near(f2, P(7.6, -12.0))], (2.4, 1.9), 1.8, sway=BOB)
    limbs.append(lid)
    limbs.append(ring(f"Lamp{k}", lid, 11.6, -17.0, 1.2, a, (1.7, 1.7), step=0.8))
    f3 = rib(f"Crease{k}", f"Jowl{k}", [near(jowl, P(29.6, -26.0)), P(24.0, -24.6), P(19.6, -27.6), near(jowl, P(14.2, -30.0))], (1.6, 1.3), 1.8, sway=BOB)
    limbs.append(f3)
    snout = shape(f"Dome{k}", core, [P(0.4, -21.0), P(6.0, -21.6), P(10.6, -25.6), P(11.6, -31.0), P(9.0, -36.4), P(4.6, -39.0), P(0.4, -39.6)], (2.4, 1.9), 2.2, sway=BOB)
    limbs.append(snout)
    limbs.append(ring(f"LampNose{k}", snout, 4.8, -30.4, 2.1, a, (1.9, 1.9), step=1.0))
    belly = shape(f"Side{k}", core, [P(0.5, -50.0), P(12.0, -50.0), P(24.0, -50.0), P(32.0, -56.0), P(36.0, -66.0), P(33.0, -76.0), P(24.0, -83.0), P(12.0, -87.0), P(0.5, -88.0)], (2.0, 1.6), 3.0)
    limbs.append(belly)
    leg = shape(f"Fore{k}", belly, [near(belly, P(33.0, -76.0)), P(36.0, -82.0), P(35.0, -90.0), P(31.0, -88.0), P(27.6, -91.0), P(24.6, -88.0), near(belly, P(25.0, -82.2))], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.72,), (0.6, 1.8, 3.4)) + K.plates(jowl, (0.12, 0.24), (0.6, 1.8, 3.6)) + K.plates(belly, (0.34, 0.44), (0.6, 2.0, 4.0)) + K.plates(leg, (0.3,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Fold{k}", f"Lid{k}", f"Jowl{k}", f"Dome{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Dome{k}", "Fold{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the belly swings.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it squeals.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "down to the ground.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one more fold.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Potbelly",
    "premise": "A small round pig whose forehead has slid down over its eyes. It steers by nose. Its belly arrives slightly after the rest of it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 9.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sus domesticus (Vietnamese pot-bellied pig)", "kept": ["deep folds over the eyes", "a round snout", "a belly to the ground"],
              "changed": ["the heart on its brow", "one pig made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.6, "feel": "Trots. The belly swings the other way."},
}
