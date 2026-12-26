"""The Carassius: a telescope goldfish, a ball gown with two very surprised eyes.

THE REAL ANIMAL (Carassius auratus, the demekin): a thousand years of people keeping the odd ones. A body like an egg, eyes out on stalks, and a tail so long and split so many ways that it can hardly swim and does not seem to mind.
THE HYPERSEA'S: N = 2, seen from above. A fat egg of a body in round scales, two great round eyes standing right out from the sides of its face, short wide side fins, and a tail of four long veils that spread wider than all the rest of it.

PRISMS: 3 down the flank (6) + 2 along each outer veil (4) + 1 sting = 11.
MOTION (science): the body waggles, a good deal, for very little; the veils arrive late and settle later.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

VEIL = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.6, "pow": 1.5}
FAN = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(10.6, 10.6), P(12.0, 15.0), P(9.4, 22.0), P(5.0, 27.0), P(0.3, 28.6)], (2.1, 1.8), 1.8)
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(13.0, 9.0), P(20.0, 0.0), P(23.0, -14.0), P(20.0, -28.0), P(12.0, -40.0), P(5.4, -48.0), P(3.0, -54.0)], (2.4, 2.0), 1.9)
    limbs += [face, side]
    limbs.append(rib(f"Stalk{k}", f"Face{k}", [K.along(face, 0.42)[0], P(15.0, 18.4)], (3.6, 3.4), 1.6))          # a stalk, and the eye on the end of it
    ball = rib(f"Lamp{k}", f"Stalk{k}", [P(15.0, 18.4)] + [P(*q) for q in loop(20.2, 19.6, 5.4, 5.4, 12)], (2.0, 2.0), 1.8)
    limbs.append(ball)
    limbs.append(rib(f"Mark{k}", f"Lamp{k}", [K.along(ball, 0.5)[0]] + [P(*q) for q in loop(20.8, 19.8, 2.4, 2.4, 8)], (1.5, 1.5), 1.4))
    limbs.append(K.hoop(f"Hoop{k}_0", side, a, -14.0 - S, 0.95, (1.4, 1.4), 3.0))
    for j, (r, z, w) in enumerate(((5.0, 0.0, 4.2), (13.4, -3.4, 4.2), (5.0, -12.0, 4.4), (14.4, -14.6, 4.4), (5.0, -24.4, 4.2), (13.0, -26.0, 4.0), (4.4, -36.0, 3.6))):          # round scales
        limbs.append(rib(f"Scale{k}_{j}", "Core", [[0, 0, z - S], P(r - w, z + 0.6), P(r - 0.7 * w, z - 0.75 * w), P(r, z - 1.1 * w), P(r + 0.7 * w, z - 0.75 * w), P(r + w, z + 0.6)], (1.3, 1.1), 2.8))
    fin = rib(f"Fin{k}_0", f"Side{k}", [K.along(side, 0.24)[0], P(29.0, -1.0), P(35.0, -8.0), P(34.0, -16.0)], (1.6, 0.9), 2.2, sway=FAN)
    under = rib(f"Fin{k}_1", f"Side{k}", [K.along(side, 0.40)[0], P(28.0, -12.0), P(34.0, -16.0)], (1.2, 0.9), 2.2, sway=FAN)
    limbs += [fin, under]
    membranes.append(K.web(f"Fin{k}_0", f"Fin{k}_1", 2))
    hip = K.along(side, 0.985)[0]
    veils = (([P(16.0, -58.0), P(33.0, -68.0), P(46.0, -84.0), P(51.0, -102.0), P(47.0, -118.0)], [P(9.0, -62.0), P(20.0, -76.0), P(30.0, -92.0), P(37.0, -107.0), P(47.0, -118.0)]),
             ([P(7.0, -64.0), P(15.4, -80.0), P(23.0, -98.0), P(27.0, -114.0), P(23.0, -128.0)], [P(3.6, -66.0), P(6.4, -82.0), P(9.6, -100.0), P(14.0, -116.0), P(23.0, -128.0)]))
    for j, (outer, inner) in enumerate(veils):          # the gown: two veils a side
        limbs.append(rib(f"Fluke{k}_{j}_0", f"Side{k}", [hip] + outer, (1.9, 0.7), 2.8, sway=VEIL))
        limbs.append(rib(f"Fluke{k}_{j}_1", f"Side{k}", [hip] + inner, (1.4, 0.7), 2.8, sway=VEIL))
        membranes.append(K.web(f"Fluke{k}_{j}_0", f"Fluke{k}_{j}_1", 3))
    prisms += K.plates(side, (0.34, 0.50, 0.66), (0.5, 2.0, 4.4)) + K.plates(limbs[-4], (0.34, 0.56), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 31.6, 5.0))
SKIN = ["Lamp{k}", "Mark{k}", "Stalk{k}", "Fin{k}_1", "Hoop{k}_0"] + [f"Scale{{k}}_{j}" for j in range(7)] + [f"Fluke{{k}}_{j}_1" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it left the room. The dress is still leaving.", grow=[("stream", "Fluke{k}_0_0", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "it is not angry. That is just its face.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Fin{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder. It was hoping you would notice.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the dress has a dress.", grow=[("thread", "Fluke{k}_0_0", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Carassius",
    "premise": "It has seen something. It has always just seen something.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Telescope goldfish (Carassius auratus)", "kept": ["round eyes standing out on stalks", "a body like an egg", "a tail of long veils wider than the fish"],
              "changed": ["no up: two faces the same", "a sting between the veils"], "vessel": "no hull wears a gown"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Waggle. Drift. Look astonished."},
}
