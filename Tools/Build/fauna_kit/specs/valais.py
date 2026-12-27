"""The Valais: somebody has knitted it and left the face till last.

THE REAL ANIMAL (Ovis aries, the Valais blacknose): a mountain sheep of the high valleys round Zermatt. It is all long white
curls, with a face, ears, knees and feet as black as soot, so that on snow it seems to be a hole looking at you. Both rams and
ewes carry corkscrew horns. It is so calm with people that Swiss families put it on the invitation list.

THE HYPERSEA'S: N = 2, one sheep from in front: a mop of curls, corkscrew horns out to both sides, soft ears under them, and a face
that is only darkness with two lit eyes and a pale nose in it. A cloud of wool, dark knees, four small feet.

PRISMS: 2 on each horn (4) + 3 round each side of the wool (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the curls swing after it stops.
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


WOOL = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.5, "pow": 1.4}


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
    mop = shape(f"Crown{k}", core, [P(0.4, 1.4), P(5.0, 1.8), P(10.0, 1.0), P(14.0, -2.4), P(14.6, -7.6), P(11.6, -11.0), P(8.6, -9.6), P(8.0, -14.6), P(4.6, -16.0), P(3.0, -12.4), P(0.4, -17.0)], (2.2, 1.8), 2.0, sway=WOOL)          # curls over the brow
    limbs.append(mop)
    outA = rib(f"Prong{k}", f"Crown{k}", [near(mop, P(12.0, 0.2)), P(20.0, 3.8), P(29.0, 2.6), P(36.0, -4.0), P(37.6, -13.0), P(34.0, -21.0), P(26.6, -23.6), P(21.0, -20.0), P(20.4, -13.6), P(24.4, -10.4)], (2.0, 1.6), 2.4, sway=BOB)
    outB = rib(f"Twist{k}", f"Crown{k}", [near(mop, P(14.4, -5.4)), P(20.0, -3.4), P(26.0, -3.0), P(31.0, -7.0), P(32.4, -13.0), P(30.4, -18.0), P(26.6, -19.6), P(23.6, -17.4), P(23.4, -13.6), P(24.8, -11.4)], (1.7, 1.4), 2.4, sway=BOB)          # a corkscrew seen from its end
    limbs += [outA, outB]
    membranes.append(K.web(outA, outB, 3, every=2.2))
    horn = outA
    ear = shape(f"Tab{k}", mop, [near(mop, P(12.0, -10.8)), P(17.0, -12.0), P(20.0, -19.0), P(27.0, -25.0), P(24.0, -29.0), P(17.0, -26.0), P(13.8, -18.0)], (1.8, 1.4), 2.4, sway=BOB)
    limbs.append(ear)
    jaw = rib(f"Mask{k}", f"Crown{k}", [near(mop, P(12.6, -13.0)), P(13.6, -20.0), P(12.4, -28.0), P(9.6, -36.0), P(5.4, -41.0), P(0.5, -42.4)], (1.6, 1.3), 2.6, sway=BOB)          # the edge of the dark
    limbs.append(jaw)
    eye_ = shape(f"Bead{k}", jaw, [near(jaw, P(13.0, -18.0)), P(8.6, -16.4), P(5.6, -19.4), P(8.0, -23.4), near(jaw, P(13.2, -21.6))], (2.8, 2.2), 1.6, sway=BOB)
    limbs.append(eye_)
    nose = shape(f"Nose{k}", core, [P(0.4, -33.0), P(3.0, -31.6), P(5.4, -32.6), P(4.4, -35.0), P(0.8, -37.0)], (2.8, 2.2), 1.6, sway=BOB)
    limbs.append(nose)
    pts, C = [], [(19.0, -33.0, 7.0, 60, -70), (28.0, -42.0, 7.6, 80, -60), (31.0, -54.0, 7.6, 60, -80), (27.0, -66.0, 7.4, 30, -110), (17.0, -72.0, 7.0, 0, -140), (6.0, -73.0, 6.4, -20, -150)]
    import math as m
    for r0, z0, R, w0, w1 in C:          # round curls, one after another
        for s in (0.0, 0.33, 0.67, 1.0):
            w = m.radians(w0 + (w1 - w0) * s); pts.append(P(max(0.5, r0 + R * m.cos(w)), z0 + R * m.sin(w)))
    pts.append(P(0.5, -74.0))
    wool = rib(f"Side{k}", f"Mask{k}", [near(jaw, P(13.0, -25.0))] + pts, (1.9, 1.5), 2.2, sway=WOOL)
    hem = rib(f"Hem{k}", f"Mask{k}", [near(jaw, P(12.4, -29.0)), P(12.6, -32.0), P(12.4, -37.0), P(9.4, -42.6), P(5.0, -46.0), P(0.5, -47.0)], (1.6, 1.3), 2.6, sway=WOOL)
    limbs += [wool, hem]
    membranes.append(K.web(wool, hem, 5, every=2.6))
    leg = shape(f"Fore{k}", wool, [near(wool, P(8.4, -79.0)), P(7.6, -84.0), P(18.0, -84.0), near(wool, P(17.6, -79.0))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    hoof = shape(f"Hoof{k}", leg, [near(leg, P(12.0, -84.0)), P(12.0, -90.0), P(8.4, -92.0), P(7.6, -97.0), P(17.6, -97.0), P(16.8, -92.0), P(13.4, -90.0), near(leg, P(13.4, -84.0))], (2.0, 1.6), 2.2)
    limbs.append(hoof)
    prisms += K.plates(horn, (0.46, 0.60), (0.6, 1.8, 3.4)) + K.plates(wool, (0.36, 0.50, 0.64), (0.6, 2.0, 3.8)) + K.plates(leg, (0.44,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Crown{k}", f"Tab{k}", f"Bead{k}", f"Nose{k}", f"Fore{k}", f"Hoof{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Nose{k}", "Prong{k}", "Tab{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the curls swing.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a corkscrew.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "another winter's wool.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer curls.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Valais",
    "premise": "A sheep made of long white curls, with corkscrew horns and no face, only a dark place with two eyes in it. It is very pleased to see you.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 4.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ovis aries (Valais blacknose sheep)", "kept": ["a black face in white curls", "corkscrew horns", "black legs"],
              "changed": ["the heart in its curls", "one sheep made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.6, "feel": "Trots, and all of it bounces."},
}
