"""The Watusi: a slim ordinary cow under the largest horns any cow has ever carried.

THE REAL ANIMAL (Bos taurus, the Ankole-Watusi): the horns can reach two and a half metres tip to tip. They are full of blood vessels and work as radiators.
THE HYPERSEA'S: N = 2, seen from above. Two enormous thick horns sweep out and round to the front, wider than the animal is long in the leg; a narrow head, soft ears, a plain square body.

PRISMS: 6 down the flank a side (12) + 1 sting = 13.
MOTION (science): it walks as if it were carrying something full to the brim.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 86.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -29.0], [0, 0, -58.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 50.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(6.6, 9.0), P(7.6, 13.0), P(5.4, 20.0), P(4.4, 27.0), P(5.4, 32.0), P(3.6, 35.4), P(0.3, 36.0)], (2.2, 1.8), 1.6)          # a long face with a square muzzle
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(8.0, 18.0, 1.4, 1.6, 7)], (1.3, 1.3), 0.9)
    pore = rib(f"Pore{k}", f"Face{k}", [K.along(face, 0.88)[0]] + [P(*q) for q in loop(2.6, 32.0, 0.9, 1.2, 7)], (0.9, 0.9), 0.8)
    ear = rib(f"Ear{k}", f"Face{k}", [K.along(face, 0.16)[0], P(11.0, 7.6), P(15.0, 5.0), P(17.6, 1.0)], (2.8, 0.8), 1.7)
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.24)[0], P(18.0, 14.6), P(31.0, 17.4), P(43.0, 22.4), P(51.0, 30.0), P(53.6, 38.4), P(50.0, 46.0)], (7.0, 1.0), 2.2, normal=[1.0, 0.0, 0.0])          # out, and round to the front
    limbs += [face, lamp, pore, ear, horn]
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(6.0, 3.0), P(7.0, -5.0), P(11.6, -12.0), P(12.4, -26.0), P(12.4, -42.0), P(13.0, -56.0), P(9.6, -66.0), P(3.0, -71.0), P(0.3, -71.4)], (2.2, 2.0), 1.9)
    limbs.append(side)
    for j in range(7):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (0.0, -13.0, -23.0, -33.0, -43.0, -53.0, -63.0)[j] - S, 0.85, (1.3, 1.3), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -13.0, -LONG + 10.0, step=3.4))
    for j, (t, pts) in enumerate(((0.40, ((19.0, -27.0), (23.6, -21.0), (23.0, -11.0))), (0.74, ((19.6, -64.0), (22.0, -75.0), (21.0, -87.0))))):
        q = K.along(side, t)[0]
        leg = rib(f"Reach{k}_{j}", f"Side{k}", [q, *(P(*p) for p in pts)], (5.0, 2.2), 1.9, sway=WALK)
        limbs.append(leg)
        s = 1 if j == 0 else -1
        r2, z2 = pts[-1]
        for i, d in enumerate((-1.5, 1.5)):          # a split hoof
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Reach{k}_{j}", [K.along(leg, 0.98)[0], P(r2 + d, z2 + s * 1.8), P(r2 + d * 0.6, z2 + s * 4.6)], (2.0, 0.9), 1.4, sway=WALK))
    prisms += K.plates(side, (0.30, 0.40, 0.50, 0.60, 0.70, 0.80), (0.6, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 49.6, 5.2))
SKIN = ["Ridge{k}", "Lamp{k}", "Pore{k}"] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(2)]

K.stout_all(["Horn#", "Reach#_#", "Hoop#_#"], limbs, membranes, N, (3.4, 2.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the grass here was longer yesterday.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it only has to turn its head.", grow=[("blade", "Horn{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Ear{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the horns went first. The cow is catching up.", grow=[("prop", "Horn{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "both ends of the horns are here. The cow is somewhere between.", grow=[("thread", "Reach{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Watusi",
    "premise": "It has never once fitted through a door, and it has never once minded.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ankole-Watusi cattle (Bos taurus)", "kept": ["enormous thick horns that sweep out and round to the front", "a long face with a square muzzle", "a plain square body with split hooves"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull is this wide in front"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Walk level. Turn slowly. Mind the horns."},
}
