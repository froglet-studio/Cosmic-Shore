"""The Symphysodon: a discus, a fish drawn with a pair of compasses.

THE REAL ANIMAL (Symphysodon): it lives in still black water among sunken roots, and it is round and thin so it can turn on the spot between them. Nine dark bars go down its side and come and go with its temper. It feeds its young on its own skin. When one parent has had enough, it flicks its side and the whole cloud of them crosses over to the other.
THE HYPERSEA'S: N = 2. A thin round plate, nearly a circle, with a long low fin that runs round it above and below, nine bars from edge to edge, a very small mouth, a short fan of a tail, and a pair of clear small fins that row.

PRISMS: 4 round each long fin (8) + 1 on each half of the tail (2) + 1 sting = 11.
MOTION (science): it turns on the spot. Only the small fins row.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.3, "pow": 1.1}
WAVE = {"dir": [0, 1, 0], "amp": 4.0, "waves": 1.0, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 50.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 48.4), P(7.0, 45.0), P(20.0, 38.0), P(34.0, 25.0), P(42.0, 8.0), P(43.0, -8.0), P(36.0, -26.0), P(23.0, -40.0), P(9.0, -47.0), P(7.0, -54.0)], (3.0, 2.4), 4.4)          # half a circle
    limbs.append(body)
    fin = rib(f"Sail{k}", f"Side{k}", [K.along(body, 0.27)[0], P(43.0, 24.0), P(52.0, 8.0), P(54.0, -12.0), P(48.0, -32.0), P(35.0, -49.0), P(21.0, -54.0), K.along(body, 0.86)[0]], (2.6, 1.8), 5.0, sway=WAVE)          # a long low fin that follows it round
    limbs.append(fin)
    membranes.append(K.web(body, fin, 2))
    prisms += K.plates(fin, (0.24, 0.40, 0.56, 0.72), (0.5, 2.0, 5.0))
    for i, x in enumerate((0.21, 0.29, 0.37, 0.46, 0.55, 0.64, 0.73, 0.82)):          # bars, edge to edge
        e = K.along(body, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [e, P(0.5 * r0, z0 + S + 1.8), P(2.4, z0 + S + 2.4)], (2.8, 2.8), 9.0))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(body, 0.11)[0]] + [P(11.0 + 4.0 * math.cos(q * 2 * math.pi / 8), 31.0 + 4.0 * math.sin(q * 2 * math.pi / 8)) for q in range(9)], (2.2, 2.2), 3.0, normal=out))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(body, 0.985)[0], P(13.0, -64.0), P(22.0, -76.0)], (2.6, 1.6), 5.0)          # a short fan of a tail
    fhem = rib(f"FanHem{k}", f"Fan{k}", [K.along(fan, 0.98)[0], P(11.0, -77.0), P(0.6, -75.0)], (1.8, 1.8), 6.0)
    limbs += [fan, fhem]
    prisms += K.plates(fan, (0.55,), (0.5, 1.8, 4.6))
    case = rib(f"Case{k}", None, [Q(1.8, 48.4), Q(7.0, 30.0), Q(8.0, 8.0), Q(5.0, -20.0), Q(1.0, -44.0)], (2.4, 2.4), 9.0)          # thin, but not that thin
    limbs.append(case)
    e = K.along(case, 0.36)[0]
    oar = rib(f"Oar{k}", f"Case{k}", [e, Q(18.0, 12.0), Q(27.0, 0.0)], (2.4, 1.2), 5.0, sway=ROW)
    ohem = rib(f"OarHem{k}", f"Case{k}", [K.along(case, 0.48)[0], Q(14.0, -4.0), Q(26.0, -2.0)], (1.8, 1.2), 5.0, sway=ROW)
    limbs += [oar, ohem]
    membranes.append(K.web(oar, ohem, 2))
membranes.append(K.web("Side0", "Side1", 2))
membranes.append(K.web("Fan0", "Fan1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Case{k}", "Lamp{k}", "FanHem{k}", "OarHem{k}"] + [f"Band{{k}}_{i}" for i in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "only the small fins row.", grow=[("stream", "Oar{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "nine bars, and they come and go with its temper.", grow=[("blade", "Sail{k}", 0.6, (1.0, 0.0, -0.3), 7.0)], thorns=["Fan{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a cloud of young, feeding on its side.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it turns on the spot and is somewhere else.", grow=[("thread", "Sail{k}", 0.6, (1.0, 0.0, 0.3), 9.0)]),
}


SPEC = {
    "species": "Symphysodon",
    "premise": "A fish drawn with a pair of compasses.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Discus (Symphysodon)", "kept": ["a thin round plate with a long low fin above and below", "dark bars from edge to edge"],
              "changed": ["the same above as below, because there is no up", "a sting beyond the tail"], "vessel": "no hull is a disc on edge"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Turn on the spot. Only the small fins row."},
}
