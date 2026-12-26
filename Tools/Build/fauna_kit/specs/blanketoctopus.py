"""The Blanket Octopus: a small round octopus that has let down one enormous cloak, long as a bed sheet and ruled with cords.

THE REAL ANIMAL (Tremoctopus violaceus): she unrolls them when something is following her, and can drop a piece and leave.
THE HYPERSEA'S: N = 2, seen from above. The Octopus is eight free arms; here two of them carry cloth and the others are nearly forgotten.

PRISMS: 4 down the outer hem a side, + 1 sting = 9.
MOTION (science): a slow ripple runs down each cloak from the shoulder to the hem.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

CLOTH = {"dir": [1, 0.8, 0], "amp": 5.0, "waves": 0.9, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 28.0], [0, 0, -LONG - 62.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    bell = rib(f"Bell{k}", None, [P(2.2, 3.6), P(10.2, 3.0), P(12.0, -4.0), P(10.8, -11.0), P(7.6, -16.6), P(6.0, -19.0)], (1.9, 1.6), 1.9)
    crown = rib(f"Crown{k}", f"Bell{k}", [P(10.2, 3.0), P(8.6, 8.4), P(5.0, 12.2), P(0.4, 13.6)], (1.7, 1.4), 1.8)
    cap = rib(f"Cap{k}", f"Bell{k}", [P(6.0, -19.0), P(8.0, -22.0), P(6.6, -27.0), P(3.6, -30.0)], (1.7, 1.5), 1.7)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(8.4, -22.6, 3.0, 3.0, 10)], (1.9, 1.8), 1.2)
    limbs += [bell, crown, cap, lamp]
    out = rib(f"Outer{k}", f"Cap{k}", [K.along(cap, 0.55)[0], P(16.0, -25.0), P(26.0, -33.0), P(31.0, -48.0), P(32.0, -66.0), P(33.4, -84.0), P(31.0, -98.0)], (1.9, 0.9), 2.6, sway=CLOTH)
    inn = rib(f"Inner{k}", f"Cap{k}", [K.along(cap, 0.92)[0], P(5.4, -38.0), P(6.4, -52.0), P(6.0, -68.0), P(7.0, -84.0), P(8.6, -95.0)], (1.5, 0.8), 2.6, sway=CLOTH)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 7))
    pts = [K.along(out, 1.0)[0]]
    for j in range(4):          # the hem, torn into points
        r = 31.0 - 5.4 * j
        pts += [P(r - 2.6, -95.6 - 0.4 * j), P(r - 5.0, -99.0 + 0.6 * j)]
    pts += [K.along(inn, 1.0)[0]]
    limbs.append(rib(f"Hem{k}", f"Outer{k}", pts, (1.0, 0.9), 2.2, sway=STILL))
    for j, (c, low) in enumerate(((0.28, -88.0), (0.52, -93.0), (0.76, -86.0))):          # cords down the cloth
        pts = [K.along(inn, 0.02)[0]]
        for u in (0.25, 0.5, 0.75, 0.95):
            (r0, z0), (r1, z1) = K.rz(K.along(inn, u)[0]), K.rz(K.along(out, 0.18 + 0.80 * u)[0])
            pts.append(P(r0 + (r1 - r0) * c, z0 + (z1 - z0) * c + S))
        limbs.append(rib(f"Cord{k}_{j}", f"Inner{k}", pts, (0.9, 0.6), 2.8, sway=CLOTH))
    for j, (s, pts) in enumerate(((0.08, ((13.0, -15.0), (22.0, -9.0), (32.0, -8.0), (40.0, -14.0), (41.6, -22.0), (37.6, -26.0), (34.4, -22.6), (36.6, -19.4))),
                                  (0.26, ((14.0, -20.0), (25.0, -20.0), (35.0, -30.0), (42.0, -42.0), (45.4, -54.0), (42.4, -60.0), (38.4, -56.6), (40.2, -52.4))))):          # the free arms, coiled at the ends
        arm = rib(f"Curl{k}_{j}", f"Cap{k}", [K.along(cap, s)[0]] + [P(*q) for q in pts], (2.2, 0.7), 2.0, sway=FORE)
        limbs.append(arm)
        for i in range(4):          # cups
            q, w = K.rz(K.along(arm, 0.20 + 0.13 * i)[0]), 1.0
            limbs.append(rib(f"Cup{k}_{j}{i}", arm["name"], [K.along(arm, 0.20 + 0.13 * i)[0]] + [P(*c) for c in loop(q[0] + 0.4, q[1] + S - 1.9, 0.9, 0.9, 5)], (0.7, 0.8), 1.0, sway=STILL))
    prisms += K.plates(out, (0.30, 0.48, 0.66, 0.84), (0.5, 1.7, 4.0))
membranes += [K.web("Inner0", "Inner1", 3), K.web("Bell0", "Bell1", 3), K.web("Crown0", "Crown1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 61.6, 5.0))
SKIN = ["Lamp{k}", "Hem{k}"] + [f"Cord{{k}}_{j}" for j in range(3)] + [f"Cup{{k}}_{j}{i}" for j in range(2) for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "she turns, and the cloth is still arriving.", grow=[("stream", "Outer{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "she let you see all of it. That was the warning.", grow=[("blade", "Bell{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Outer{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a small person in a very large coat.", grow=[("prop", "Bell{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the curtains open, and there is nobody behind them.", grow=[("thread", "Curl{k}_1", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "BlanketOctopus",
    "premise": "She is the size of a melon until she is the size of a room.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Blanket octopus (Tremoctopus violaceus)", "kept": ["two cloaks longer than the body", "coiled free arms", "a small round body"],
              "changed": ["only six arms drawn", "no up: two faces the same", "a sting between the cloaks"], "vessel": "no hull wears a cape"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Glide and let the cloaks open. Turn sharp to fold them."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
