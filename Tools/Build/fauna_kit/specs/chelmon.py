"""The Chelmon: a butterflyfish with a pair of tweezers for a face.

THE REAL ANIMAL (Chelmon rostratus): it lives on a reef full of holes, and in every hole is something small that feels safe. Four copper bands go down its side. On the back of its fin is a round black eye that is not an eye. Whatever comes for its head goes for the wrong end, and it leaves in the other direction.
THE HYPERSEA'S: N = 2. A flat body, nearly round, drawn out in front into a very long thin snout, two tall fins that slope back to a corner, four broad bands, a false eye in the corner of each fin, a short square tail, and two small fins that row.

PRISMS: 3 along each tall fin (6) + 1 on each side of the snout (2) + 1 on each half of the tail (2) + 1 sting = 11.
MOTION (science): it hangs at the mouth of a hole, and backs away, and hangs at the next.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.3, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 72.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 70.4), P(2.6, 52.0), P(4.6, 38.0), P(12.0, 29.0), P(26.0, 17.0), P(34.0, 1.0), P(34.0, -16.0), P(25.0, -32.0), P(10.0, -41.0), P(7.0, -47.0)], (2.4, 2.4), 4.4)          # a pair of tweezers, then half a plate
    limbs.append(body)
    fin = rib(f"Sail{k}", f"Side{k}", [K.along(body, 0.50)[0], P(41.0, 6.0), P(52.0, -12.0), P(60.0, -34.0), P(44.0, -45.0), P(28.0, -47.0), K.along(body, 0.91)[0]], (2.6, 1.8), 5.0)          # tall, and it slopes back to a corner
    limbs.append(fin)
    root = rib(f"SailHem{k}", f"Side{k}", [K.along(body, x)[0] for x in (0.50, 0.58, 0.66, 0.74, 0.82, 0.90)], (1.2, 1.2), 9.0)
    limbs.append(root)
    membranes.append(K.web(root, fin, 2))
    prisms += K.plates(fin, (0.20, 0.36, 0.52), (0.5, 2.0, 5.0)) + K.plates(body, (0.13,), (0.5, 1.8, 4.6))
    limbs.append(rib(f"Spot{k}", f"Sail{k}", [K.along(fin, 0.56)[0]] + [P(45.0 + 5.4 * math.cos(q * 2 * math.pi / 9), -31.0 + 5.4 * math.sin(q * 2 * math.pi / 9)) for q in range(10)], (3.0, 3.0), 3.4, normal=out))          # an eye that is not an eye
    for i, (x, b) in enumerate(((0.43, 2.0), (0.55, 2.0), (0.68, 0.0), (0.81, -2.0))):          # four broad bands
        e = K.along(body, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [e, P(0.55 * r0, z0 + S + b * 0.7), P(1.6, z0 + S + b)], (5.4, 5.4), 7.0, normal=out))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(body, 0.30)[0]] + [P(8.0 + 3.0 * math.cos(q * 2 * math.pi / 7), 27.0 + 3.0 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.0, 2.0), 3.0, normal=out))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(body, 0.985)[0], P(11.0, -56.0), P(17.0, -67.0)], (2.6, 1.6), 5.0)
    fhem = rib(f"FanHem{k}", f"Fan{k}", [K.along(fan, 0.98)[0], P(9.0, -68.0), P(0.6, -67.0)], (1.8, 1.8), 6.0)
    limbs += [fan, fhem]
    prisms += K.plates(fan, (0.55,), (0.5, 1.8, 4.6))
    case = rib(f"Case{k}", None, [Q(1.8, 70.4), Q(2.4, 44.0), Q(7.0, 20.0), Q(7.0, -8.0), Q(1.0, -40.0)], (2.4, 2.4), 10.0)
    limbs.append(case)
    oar = rib(f"Oar{k}", f"Case{k}", [K.along(case, 0.50)[0], Q(18.0, 8.0), Q(26.0, -4.0)], (2.4, 1.2), 5.0, sway=ROW)
    ohem = rib(f"OarHem{k}", f"Case{k}", [K.along(case, 0.62)[0], Q(14.0, -7.0), Q(25.0, -6.0)], (1.8, 1.2), 5.0, sway=ROW)
    limbs += [oar, ohem]
    membranes.append(K.web(oar, ohem, 2))
membranes.append(K.web("Side0", "Side1", 2))
membranes.append(K.web("Fan0", "Fan1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Case{k}", "SailHem{k}", "Lamp{k}", "Spot{k}", "FanHem{k}", "OarHem{k}"] + [f"Band{{k}}_{i}" for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "whatever is in the hole feels safe.", grow=[("stream", "Side{k}", 0.14, (0.5, 0.0, -1.0), 7.0)]),
    "Charge": K.form(limbs, N, "bite the eye. It is not the eye.", grow=[("blade", "Sail{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Fan{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "four copper bands, and it does not hide.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it left by the other end.", grow=[("thread", "Sail{k}", 0.5, (1.0, 0.0, 0.3), 9.0)]),
}


SPEC = {
    "species": "Chelmon",
    "premise": "A pair of tweezers for a face, and an eye that is not an eye.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Copperband butterflyfish (Chelmon rostratus)", "kept": ["a nearly round flat body with a very long thin snout", "four broad bands", "a false eye in the corner of the fin"],
              "changed": ["the same above as below, so it has two false eyes", "a sting beyond the tail"], "vessel": "no hull has a decoy eye"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang at a hole. Back away. Hang at the next."},
}
