"""The Gerrothorax: a lid. It opens upward.

THE REAL ANIMAL (Gerrothorax pulcherrimus): flat as a dropped plate, it lay on the floors of Triassic rivers for hours, with its lower jaw resting on the mud. When something swam over, it did not drop the jaw. It lifted the head. It never grew up in the ordinary way, and kept three feathery gills on each side of its neck all its life.
THE HYPERSEA'S: N = 2. In one plane, a head like a broad boomerang, far wider than it is long, two eyes close together, three feathered gills a side, a broad soft body, four little hands and a thick tail. In the other, how flat it is.

PRISMS: 4 on each edge of the body (8) + 1 on each back hand (2) + 1 sting = 11.
MOTION (science): nothing. Nothing. Lid.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -88.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WAFT = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.3, "pow": 1.2}
PAD = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: hardly anything
    lid = rib(f"Lid{k}", None, [P(1.8, 24.4), P(14.0, 20.0), P(30.0, 15.0), P(47.0, 12.0), P(50.0, 20.0), P(43.0, 34.0), P(28.0, 43.0), P(12.0, 46.0), P(0.4, 46.5)], (3.4, 2.2), 3.0)          # a head like a boomerang
    limbs.append(lid)
    limbs.append(rib(f"Lamp{k}", f"Lid{k}", [K.along(lid, 0.10)[0]] + [P(*q) for q in loop(8.0, 32.0, 3.4, 4.2, 12)], (2.2, 2.2), 1.5))
    edge = rib(f"Side{k}", f"Lid{k}", [K.along(lid, 0.12)[0], P(17.0, 9.0), P(25.0, -8.0), P(30.0, -28.0), P(28.0, -50.0), P(17.0, -66.0), P(11.0, -80.0), P(7.0, -96.0), P(2.0, -108.0)], (3.0, 1.8), 3.4)
    limbs.append(edge)
    prisms += K.plates(edge, (0.30, 0.44, 0.58, 0.72), (0.5, 2.1, 5.2))
    for i, (t, r1, z1, r2, z2) in enumerate(((0.10, 38.0, 4.0, 59.0, 2.0), (0.14, 38.0, -3.0, 58.0, -8.0), (0.18, 37.0, -10.0, 53.0, -18.0))):          # three gills it never gave up
        gill = rib(f"Gill{k}_{i}", f"Side{k}", [K.along(edge, t)[0], P(r1, z1), P(r2, z2)], (2.4, 0.8), 3.2, sway=dict(WAFT, phase=0.8 * i))
        limbs.append(gill)
        for j in range(4):
            q, e = K.along(gill, 0.42 + 0.16 * j)[0], K.along(gill, 0.46 + 0.16 * j)[0]
            r0, z0, dr, dz = K.rz(q)[0], q[2] + S, K.rz(e)[0] - K.rz(q)[0], e[2] - q[2]
            n = math.hypot(dr, dz)
            limbs.append(rib(f"Hair{k}_{i}_{j}", f"Gill{k}_{i}", [q, P(r0 + 6.0 * dz / n + 2.0, z0 - 6.0 * dr / n - 2.0)], (1.0, 0.4), 4.0, sway=dict(WAFT, phase=0.8 * i)))
    for name, t, pts, toes in (("Fore", 0.37, ((39.0, -41.0), (47.0, -40.0)), ((56.0, -34.0), (58.0, -42.0), (53.0, -49.0))), ("Hind", 0.60, ((31.0, -74.0), (39.0, -80.0)), ((48.0, -77.0), (48.0, -86.0), (41.0, -91.0)))):          # four little hands
        leg = rib(f"{name}{k}", f"Side{k}", [K.along(edge, t)[0]] + [P(*q) for q in pts], (4.4, 2.8), 3.2, sway=PAD)
        limbs.append(leg)
        if name == "Hind":
            prisms += K.plates(leg, (0.45,), (0.5, 1.6, 3.8))
        w = K.along(leg, 0.96)[0]
        limbs += [rib(f"{name}Toe{k}_{j}", f"{name}{k}", [w, P(*q)], (1.8, 0.8), 3.0, sway=PAD) for j, q in enumerate(toes)]
    limbs.append(rib(f"Case{k}", None, [Q(1.8, 24.4), Q(6.0, 14.0), Q(7.0, -10.0), Q(5.0, -48.0), Q(1.4, -100.0)], (2.0, 1.4), 4.8))
membranes += [K.web("Lid0", "Lid1", 2), K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}"] + [f"{n}Toe{{k}}_{j}" for n in ("Fore", "Hind") for j in range(3)] + [f"Hair{{k}}_{i}_{j}" for i in range(3) for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "lid.", grow=[("stream", "Gill{k}_0", 0.95, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it did not drop the jaw. It lifted the head.", grow=[("blade", "Gill{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Hind{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the floor of the river has two eyes.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it never grew up, and kept the gills.", grow=[("thread", "Gill{k}_0", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Gerrothorax",
    "premise": "A lid. It opens upward.",
    "role": "predator",
    "symmetry": N,
    "lead": 40.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gerrothorax pulcherrimus", "kept": ["a head like a broad boomerang", "three feathered gills a side", "a broad soft body with four little hands"],
              "changed": ["the lid is the front, because there is no up", "a sting behind the tail"], "vessel": "no hull is a lid"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Nothing. Nothing. Lid."},
}
K.solid(SPEC, hoops=2, line=False)          # drawn flat, then given its thickness
