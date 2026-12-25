"""The Silverfish: a carrot of fine scaled rings, broad at the head and running down to nothing, with two long feelers in front and three long threads behind.

THE REAL ANIMAL (Lepisma saccharinum): older than wings; it lives where it is dark and damp, and flows like a drop of quicksilver when the light comes on.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 4 down the rings a side, + 1 sting = 9.
MOTION (science): it flows, a ripple from side to side running back along the rings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 36.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def leg(name, parent, share, joints, a, wide=0.8, hook=1.8, lift=0.12, **own):
    """An insect's limb: one closed thin outline out along `joints` (r, z) and back, with two hooks at the foot."""
    q = K.rz(K.along(parent, share)[0])
    line = [q] + joints
    left, right = [], []
    for i in range(1, len(line)):
        (r0, z0), (r1, z1) = line[i - 1], line[min(i + 1, len(line) - 1)]
        d = math.hypot(r1 - r0, z1 - z0) or 1.0
        w = wide * (1.0 - 0.6 * i / (len(line) - 1))
        left.append((line[i][0] - (z1 - z0) / d * w, line[i][1] + (r1 - r0) / d * w))
        right.append((line[i][0] + (z1 - z0) / d * w, line[i][1] - (r1 - r0) / d * w))
    U = lambda p: K.lifted(p[0], a, p[1], lift * p[0])
    limb = rib(name, parent["name"], [K.along(parent, share)[0]] + [U(p) for p in left + right[::-1]] + [K.along(parent, min(1.0, share + 0.05))[0]], (1.0, 0.8), 1.9, **own)
    (r0, z0), (r1, z1) = line[-2], line[-1]
    d = math.hypot(r1 - r0, z1 - z0)
    ur, uz = (r1 - r0) / d, (z1 - z0) / d
    at = min((K.along(limb, s / 100)[0] for s in range(101)), key=lambda p: math.dist(p, U(line[-1])))
    tip = K.rz(at)
    foot = rib(name + "Hook", name, [at, U((r1 + ur * hook - uz * 1.1, z1 + uz * hook + ur * 1.1)), U((r1 + ur * 0.4, z1 + uz * 0.4)), U((r1 + ur * hook + uz * 1.1, z1 + uz * hook - ur * 1.1))], (0.6, 0.4), 1.6, **own)
    return [limb, foot]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

FLOW = {"dir": [0, 1, 0], "amp": 2.0, "waves": 1.0, "pow": 1.3}
FEEL = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.8, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0], [0, 0, -LONG - 28.0]], girth=(0.9, 0.3), design="spar", step=2.2, sway=FLOW)
limbs, membranes, prisms = [], [], []
RINGS = 11
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 5.4), P(2.6, 4.8), P(4.6, 2.4), P(5.0, -0.4), P(4.2, -2.6), P(0.4, -2.8)], (1.2, 1.0), 1.5)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.66)[0]] + [P(*q) for q in loop(3.9, 0.8, 0.6, 0.9, 6)], (1.1, 1.1), 0.8)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.48)[0], P(6.0, 8.4), P(10.6, 12.6), P(17.0, 15.2), P(24.6, 16.0)], (1.0, 0.4), 1.8, sway=FEEL)
    limbs += [face, lamp, feel]
    for j in range(RINGS):
        z, r = -3.4 - 3.05 * j, (6.4, 7.0, 7.2, 6.8, 6.3, 5.7, 5.1, 4.4, 3.7, 3.0, 2.3)[j]
        ring = rib(f"Ring{k}_{j}", "Core", [P(0.4, z), P(r * 0.7, z - 0.1), P(r, z - 1.2), P(r + 0.3, z - 2.9), P(r * 0.7, z - 2.4), P(0.4, z - 2.4)], (1.1, 0.9), 2.2, sway=dict(FLOW, phase=0.5 * j))
        limbs.append(ring)
        if j > 3 and j % 2 == 0:          # a bristle at the corner of every other ring
            q = K.along(ring, 0.56)[0]
            limbs.append(rib(f"Hair{k}_{j}", f"Ring{k}_{j}", [q, P(r + 0.9, z - 3.6), P(r + 1.2, z - 4.8)], (0.6, 0.2), 1.8, sway=dict(FLOW, phase=0.5 * j)))
    R = lambda j: K.find(limbs, f"Ring{k}_{j}")
    limbs += leg(f"Fore{k}", R(0), 0.44, [(10.0, -2.6), (13.0, 1.4)], a, sway=FORE)
    limbs += leg(f"Mid{k}", R(1), 0.48, [(11.4, -8.6), (15.0, -8.6)], a, sway=HIND)
    limbs += leg(f"Hind{k}", R(2), 0.50, [(11.2, -13.4), (14.8, -18.0)], a, sway=FORE)
    lash = rib(f"Lash{k}", "Core", [P(0.6, -LONG + 0.6), P(5.0, -LONG - 5.0), P(11.0, -LONG - 11.0), P(18.0, -LONG - 15.0), P(25.0, -LONG - 16.6)], (1.0, 0.3), 1.9, sway=FLOW)
    limbs.append(lash)
    for j in (1, 3, 5, 7):
        prisms += K.plates(R(j), (0.50,), (0.5, 1.5, 2.8))
membranes += [K.web(f"Ring0_{j}", f"Ring1_{j}", 3) for j in range(RINGS)] + [K.web("Face0", "Face1", 3)]
prisms.append(K.sting(tail, -LONG - 28.6, 4.6))
SKIN = ["Face{k}", "Lamp{k}", "Feel{k}", "Lash{k}"] + [f"Ring{{k}}_{j}" for j in range(RINGS)] + [f"Hair{{k}}_{j}" for j in (4, 6, 8, 10)]
FORMS = {
    "Time": K.form(limbs, N, "the light came on, and it ran like water.", grow=[("stream", "Ring{k}_9", 0.5, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "three threads up, and the scales on end.", grow=[("blade", "Ring{k}_2", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Lash{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "eight years old, and still eating the same book.", grow=[("prop", "Ring{k}_4", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "something was here before there were wings, and it is still here.", grow=[("thread", "Feel{k}", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Silverfish",
    "premise": "A carrot of fine scaled rings, broad at the head and running down to nothing, with two long feelers in front and three long threads behind.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Silverfish (Lepisma saccharinum)", "kept": ["the tapering scaled body", "three threads behind", "long feelers"],
              "changed": ["no up: two faces the same", "the middle thread ends in a sting"], "vessel": "no hull flows"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "It flows: quick, low, side to side, and gone under the nearest edge."},
}
