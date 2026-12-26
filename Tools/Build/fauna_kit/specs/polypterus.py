"""The Polypterus: a bichir, a fish in scale armour with a row of little flags, that can walk if it must.

THE REAL ANIMAL (Polypterus senegalus): an African river fish from a line as old as fish with bones. Along its back, instead of one fin, it flies a row of small ones, each with its own spine. It has lungs and will drown if it cannot reach the air. In 2014 some were raised on land for the better part of a year. They walked, and their bones changed to suit.
THE HYPERSEA'S: N = 2. In one plane, a blunt head with a short tube on the nose, a long even body in slanting scales, seven small flags down each edge that run into a rounded tail. In the other, two round fins, each on a stout arm like a hand on a wrist.

PRISMS: 1 on each of five flags a side (10) + 1 sting = 11.
MOTION (science): a slow ripple, one flag at a time, and a walk it keeps in reserve.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

FLAG = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "pow": 1.2}
SLOW = {"dir": [0, 1, 0], "amp": 4.0, "waves": 1.0, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 22.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the fins it walks on
    face = rib(f"Face{k}", None, [P(1.8, 20.4), P(11.4, 20.0), P(12.0, 28.0), P(10.6, 38.0), P(7.4, 46.0), P(0.3, 50.0)], (2.4, 1.6), 3.4)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.58)[0]] + [P(*q) for q in loop(8.0, 38.4, 1.5, 1.7, 8)], (1.5, 1.5), 1.2))
    limbs.append(rib(f"Pipe{k}", f"Face{k}", [K.along(face, 0.84)[0], P(8.4, 49.6), P(9.4, 53.0)], (1.4, 1.0), 2.4))          # the tube on the nose
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.24)[0], P(12.6, 8.0), P(13.0, -20.0), P(12.4, -56.0), P(10.4, -90.0), P(6.0, -112.0), P(1.0, -124.0)], (2.5, 1.5), 4.6, sway=SLOW)
    limbs.append(side)
    for j in range(7):          # the flags: a stiff spine with a small sail behind it
        t = 0.14 + 0.094 * j
        q, e = K.along(side, t)[0], K.along(side, t + 0.060)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        H = 13.0 + 0.9 * min(j, 6)
        spine = rib(f"Flag{k}_{j}", f"Side{k}", [q, P(r0 + H, z0 - 5.0)], (2.0, 0.6), 4.2, sway=dict(FLAG, phase=0.6 * j))
        hem = rib(f"Hem{k}_{j}", f"Side{k}", [e, P(r0 + 0.80 * H, z0 - 11.0)], (0.9, 0.6), 6.0, sway=dict(FLAG, phase=0.6 * j))
        limbs += [spine, hem]
        membranes.append(K.web(spine, hem, 2))
        if j in (0, 1, 3, 5, 6):
            prisms += K.plates(spine, (0.52,), (0.5, 1.6, 3.6))
    fin = rib(f"Rudder{k}", f"Side{k}", [K.along(side, 0.80)[0], P(18.0, -112.0), P(17.6, -126.0), P(10.0, -137.0), P(0.8, -140.0)], (1.7, 1.0), 4.2, sway=SLOW)          # the rounded tail
    limbs.append(fin)
    flank = rib(f"Case{k}", None, [Q(1.8, 20.4), Q(9.0, 16.0), Q(9.6, -4.0), Q(9.0, -50.0), Q(2.0, -110.0)], (1.9, 1.4), 14.0, sway=SLOW)
    limbs.append(flank)
    arm = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.10)[0], Q(17.0, 8.0), Q(22.0, 5.0)], (3.6, 2.8), 2.8, sway=FLAG)          # the stout arm
    limbs.append(arm)
    w = K.along(arm, 0.96)[0]
    rays = [rib(f"Ray{k}_{i}", f"Fore{k}", [w, Q(r, z)], (1.4, 0.6), 4.0, sway=FLAG) for i, (r, z) in enumerate(((33.0, 12.0), (37.0, 1.0), (30.0, -9.0)))]
    limbs += rays
    for u, v in zip(rays, rays[1:]):
        membranes.append(K.web(u, v, 2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Rudder0", "Rudder1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Pipe{k}", "Case{k}"] + [f"Hem{{k}}_{j}" for j in range(7)] + [f"Ray{{k}}_{i}" for i in range(3)] + [f"Flag{{k}}_{j}" for j in (2, 4)]
FORMS = {
    "Time": K.form(limbs, N, "six flags have passed. There is one more.", grow=[("stream", "Flag{k}_6", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "each flag has a spine in it.", grow=[("blade", "Flag{k}_2", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Flag{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "the armour is original.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it could walk from here.", grow=[("thread", "Fore{k}", 0.9, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Polypterus",
    "premise": "Scale armour and a row of little flags. It can walk if it must.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.2,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Grey bichir (Polypterus senegalus)", "kept": ["a row of small finlets, each on its own spine", "round fins on stout arms", "a short tube on the nose"],
              "changed": ["flags on both edges, because there is no back", "a sting past the tail"], "vessel": "no hull flies seven flags"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Ripple. Rise for air. Sink."},
}
