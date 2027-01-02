"""The Ostrich: a great round of loose plumes, a bare neck as long as the rest of it with a small flat head at the end, and two long bare limbs with two toes each.

THE REAL ANIMAL (Struthio camelus): the largest bird there is; it cannot fly and has never needed to, because nothing on two feet is quicker.
THE HYPERSEA'S: N = 2, seen from above, the neck stretched out in a run.

PRISMS: 4 on the plumes a side, + 1 sting = 9.
MOTION (science): long level strides under a body that hardly rocks; the plumes lift with the stride.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 39.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 8.6), P(1.7, 8.0), P(2.0, 6.0), P(2.9, 3.6), P(2.8, 1.2), P(1.5, -1.2), P(1.0, -6.0), P(1.1, -13.0), P(1.3, -18.0), P(2.2, -22.4)], (1.0, 0.9), 1.6)
    gape = rib(f"Gape{k}", f"Face{k}", [K.along(face, 0.45)[0], P(1.2, 5.2), P(0.3, 5.8)], (0.9, 0.8), 1.2)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.58)[0]] + [P(*q) for q in loop(2.2, 2.6, 0.9, 0.9, 8)], (1.3, 1.3), 0.8)
    limbs += [face, gape, lamp]
    round_ = rib(f"Round{k}", "Core", [P(0.6, -21.6), P(4.4, -22.4), P(8.0, -25.4), P(9.6, -30.0), P(9.2, -35.0), P(6.4, -39.4), P(2.8, -41.6), P(0.6, -42.0)], (1.3, 1.0), 1.8)
    limbs.append(round_)
    for j in range(7):          # loose plumes, each a drooping leaf of its own
        q = K.along(round_, 0.20 + 0.11 * j)[0]
        r, z = K.rz(q)
        t = math.radians(20.0 + 21.0 * j)
        L = 8.0 + 1.0 * math.sin(math.pi * j / 6)
        ur, uz = math.cos(t), -math.sin(t)
        nr, nz = -uz, ur
        limbs.append(rib(f"Plume{k}_{j}", f"Round{k}", [q, P(r + 0.45 * L * ur + 1.7 * nr, z + 0.45 * L * uz + 1.7 * nz), P(r + 0.85 * L * ur + 1.3 * nr, z + 0.85 * L * uz + 1.3 * nz), P(r + L * ur - 0.6 * nr, z + L * uz - 0.6 * nz),
                         P(r + 0.75 * L * ur - 1.6 * nr, z + 0.75 * L * uz - 1.6 * nz), P(r + 0.35 * L * ur - 1.4 * nr, z + 0.35 * L * uz - 1.4 * nz), P(r + 0.1 * ur, z + 0.1 * uz)], (0.9, 0.6), 1.9, sway=dict(SWING, phase=0.4 * j)))
    shank = rib(f"Shank{k}", f"Round{k}", [K.along(round_, 0.86)[0], P(6.6, -47.0), P(8.6, -55.0), P(8.2, -65.0), P(8.0, -73.0), P(9.2, -73.0), P(9.6, -65.0), P(10.2, -55.0), P(9.0, -47.0), P(6.0, -40.0)], (1.2, 0.9), 2.2, sway=HIND)
    toe = rib(f"Toe{k}", f"Shank{k}", [K.along(shank, 0.50)[0], P(7.2, -77.0), P(7.6, -81.4), P(9.0, -81.2), P(9.4, -76.0)], (1.1, 0.8), 1.6, sway=HIND)
    spur = rib(f"Spur{k}", f"Shank{k}", [K.along(shank, 0.54)[0], P(11.4, -75.4), P(12.2, -78.0)], (1.0, 0.6), 1.6, sway=HIND)
    limbs += [shank, toe, spur]
    prisms += K.plates(round_, (0.22, 0.40, 0.58, 0.76), (0.5, 1.6, 3.2))
membranes += [K.web("Face0", "Face1", 4), K.web("Round0", "Round1", 5)]
prisms.append(K.sting(tail, -LONG - 9.0, 5.0))
K.stout_all(["Shank#"], limbs, membranes, N, (1.6, 1.3), every=6.0)          # wide enough to see in the game
SKIN = ["Face{k}", "Gape{k}", "Lamp{k}", "Round{k}", "Shank{k}", "Toe{k}", "Spur{k}"] + [f"Plume{{k}}_{j}" for j in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "it cannot fly, and you will not catch it to say so.", grow=[("stream", "Round{k}", 0.6, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "one kick, forwards, and it is a very long limb.", grow=[("blade", "Round{k}", 0.4, (1.0, 0.0, -0.3), 8.0)], thorns=["Shank{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "twenty eggs under one round of plumes.", grow=[("prop", "Round{k}", 0.5, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "a small head above the heat, watching you from the edge of everything.", grow=[("thread", "Face{k}", 0.55, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Ostrich",
    "premise": "A great round of loose plumes, a bare neck with a small flat head at the end, and two long bare limbs with two toes each.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common ostrich (Struthio camelus)", "kept": ["the long bare neck and small head", "the round of loose plumes", "two toes to a foot"],
              "changed": ["no up: two faces the same", "a sting under the last plumes"], "vessel": "no hull runs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Long level strides: slow to start, then nothing keeps up with it."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
