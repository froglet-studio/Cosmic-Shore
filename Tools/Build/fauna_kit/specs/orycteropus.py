"""The Orycteropus: the aardvark, a donkey's ears, a pig's nose and a kangaroo's tail on one long digger.

THE REAL ANIMAL (Orycteropus afer): it digs faster than several people with spades, shuts its ears and nose, and lives on ants.
THE HYPERSEA'S: N = 2, seen from above. A long tube of a snout with a flat end, tall ears laid out, a heavy body and a thick tail.

PRISMS: 5 down the flank a side (10) + 1 sting = 11.
MOTION (science): it trundles, nose first, sweeping it from side to side; the ears turn on their own.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -52.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

DIG = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
EAR = {"dir": [1, 0, 0.6], "amp": 4.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 15.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(7.6, 9.0), P(9.4, 3.0), P(8.4, -3.0), P(6.0, -8.0)], (2.1, 1.8), 1.6)
    snout = rib(f"Snout{k}", None, [P(1.8, 10.4), P(4.0, 14.0), P(3.0, 21.0), P(2.6, 28.0), P(4.4, 31.4), P(3.6, 34.0), P(0.3, 34.4)], (1.8, 1.7), 1.6)          # a tube with a flat end
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.22)[0]] + [P(*q) for q in loop(5.0, 6.4, 1.3, 1.4, 7)], (1.2, 1.2), 0.9)
    limbs += [face, snout, lamp]
    ear = rib(f"Ear{k}", f"Face{k}", [K.along(face, 0.55)[0], P(10.0, 8.0), P(17.0, 12.6), P(25.0, 11.0), P(32.0, 4.0)], (1.8, 1.2), 1.8, sway=EAR)          # a donkey's ear, laid out and back
    ear2 = rib(f"Rear{k}", f"Face{k}", [K.along(face, 0.80)[0], P(12.0, -2.0), P(21.0, 0.0), P(32.0, 4.0)], (1.5, 1.0), 1.8, sway=EAR)
    limbs += [ear, ear2]
    membranes.append(K.web(f"Ear{k}", f"Rear{k}", 2))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.98)[0], P(8.6, -14.0), P(13.0, -24.0), P(15.0, -36.0), P(13.4, -47.0), P(8.0, -55.0), P(5.4, -62.0), P(3.2, -74.0), P(1.6, -84.0), P(0.3, -90.0)], (2.2, 1.6), 1.9)          # heavy behind, and straight on into the tail
    limbs.append(side)
    for j in range(8):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-9.0, -17.0, -25.0, -33.0, -41.0, -49.0, -59.0, -72.0)[j] - S, 0.92, (1.3, 1.3), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -18.0, -LONG - 1.0, step=3.2))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.22)[0], P(20.0, -29.0), P(26.0, -25.0)], (3.8, 2.8), 1.7, sway=DIG)
    limbs.append(arm)
    for j, (r, z) in enumerate(((24.6, -13.6), (29.4, -12.6), (33.8, -14.6), (36.6, -19.0))):          # nails like spades
        limbs.append(rib(f"Claw{k}_{j}", f"Reach{k}", [K.along(arm, 0.98)[0], P((26.0 + r) / 2, (-25.0 + z) / 2 + 0.6), P(r, z)], (2.3, 0.7), 1.8, sway=DIG))
    leg = rib(f"Shank{k}", f"Side{k}", [K.along(side, 0.48)[0], P(21.0, -52.0), P(23.0, -62.0)], (4.4, 2.8), 1.8, sway=DIG)
    limbs.append(leg)
    for j, (r, z) in enumerate(((20.0, -72.0), (24.6, -73.6), (29.0, -71.4))):
        limbs.append(rib(f"Toe{k}_{j}", f"Shank{k}", [K.along(leg, 0.98)[0], P((23.0 + r) / 2, (-62.0 + z) / 2), P(r, z)], (2.1, 0.7), 1.8, sway=DIG))
    prisms += K.plates(side, (0.18, 0.28, 0.38, 0.50, 0.66), (0.5, 1.9, 4.2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 14.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Rear{k}"] + [f"Hoop{{k}}_{j}" for j in range(8)] + [f"Toe{{k}}_{j}" for j in range(3)]

K.stout_all(["Reach#", "Shank#", "Snout#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "there was a hill here. There was an aardvark here.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "spades. Eight of them, and it is annoyed.", grow=[("blade", "Claw{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it found the ants.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the ears heard you before the nose did, and the nose is in front.", grow=[("thread", "Ear{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Orycteropus",
    "premise": "First in the dictionary, and it has never mentioned it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Aardvark (Orycteropus afer)", "kept": ["a tube of a snout with a flat end", "a donkey's ears", "digging nails like spades", "a heavy body that runs straight into a thick tail"],
              "changed": ["no up: two faces the same", "a sting at the end of the tail"], "vessel": "no hull has ears"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Nose down. Dig. Nose up."},
}
