"""The Arthropleura: a flat armoured ribbon as long as a car, plate after three-lobed plate, with a fringe of limbs down each side.

THE REAL ANIMAL (Arthropleura armata): the largest thing with a jointed shell that ever walked on land. It left tracks half a metre wide.
THE HYPERSEA'S: N = 2, seen from above. The Centipede is thin and all limbs; this one is broad, and all roof.

PRISMS: 4 down the edge a side, + 1 sting = 9.
MOTION (science): a slow wave runs back along the limbs, and the ribbon bends after it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -33.0], [0, 0, -66.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

MARCH = {"dir": [0.2, 0, 1], "amp": 2.0, "waves": 0.1, "pow": 1.2}
BEND = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.8, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
PLATES = 12
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 2.0), P(7.6, 1.4), P(9.0, 3.6), P(7.0, 7.6), P(3.6, 10.0), P(0.3, 10.6)], (1.9, 1.5), 1.7)          # a round shield of a head
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.66)[0], P(7.6, 12.6), P(11.0, 15.6), P(15.0, 16.0)], (1.1, 0.6), 1.9, sway=FORE)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.48)[0]] + [P(*q) for q in loop(6.0, 5.6, 1.1, 1.3, 7)], (1.4, 1.3), 1.0)
    edge = [P(2.0, 2.0), P(8.0, 0.6)]
    width = lambda j: (10.6, 12.6, 13.8, 14.4, 14.6, 14.5, 14.2, 13.6, 12.6, 11.0, 8.8, 6.2)[j]
    for j in range(PLATES):          # each plate comes to a point at its back corner
        z = -1.0 - 7.9 * j
        edge += [P(width(j) - 1.6, z - 0.8), P(width(j), z - 5.8), P(width(j) - 0.4, z - 7.6)]
    edge += [P(3.0, -98.6), P(0.4, -100.0)]
    hem = rib(f"Edge{k}", None, edge, (1.7, 1.3), 2.6, sway=STILL)
    limbs += [cap, feel, lamp, hem]
    seam = rib(f"Seam{k}", "Core", [[0, 0, -2.0 - S], P(4.6, -4.0), P(5.4, -20.0), P(5.6, -45.0), P(5.2, -70.0), P(3.6, -90.0), P(1.2, -98.0)], (1.1, 0.8), 3.4, sway=STILL)          # the line between the middle lobe and the side one
    limbs.append(seam)
    for j in range(PLATES):
        z = -1.0 - 7.9 * j
        w = width(j)
        if j % 2:          # every other seam goes right over the back, and gives it a vault
            limbs.append(K.hoop(f"Hoop{k}_{j}", hem, a, z - 6.6 - S, 0.42, (1.3, 1.3), 6.0, sway=STILL))
        else:
            limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z - 5.0), P(w - 0.8, z - 6.6)], (1.5, 1.2), 5.0, sway=STILL))
        s = min((i / 200 for i in range(201)), key=lambda i: math.dist(K.along(hem, i)[0], P(w - 0.6, z - 3.4)))
        limbs.append(rib(f"Stilt{k}_{j}", f"Edge{k}", [K.along(hem, s)[0], P(w + 3.4, z - 2.4), P(w + 6.4, z - 5.0 - 0.10 * j), P(w + 7.4, z - 8.4 - 0.15 * j)], (1.3, 0.5), 3.2, sway=dict(MARCH, phase=0.75 * j + math.pi * k)))
    prisms += K.plates(hem, (0.24, 0.42, 0.60, 0.78), (0.5, 1.7, 4.0))
membranes += [K.web("Seam0", "Seam1", 2), K.web("Cap0", "Cap1", 2), K.web("Edge0", "Seam0", 2), K.web("Edge1", "Seam1", 2)]
prisms.append(K.sting(tail, -LONG - 19.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Stilt{{k}}_{j}" for j in range(PLATES)] + [f"Hoop{{k}}_{j}" for j in range(PLATES)]
FORMS = {
    "Time": K.form(limbs, N, "the wave starts at the front and has a long way to go.", grow=[("stream", "Edge{k}", 0.3, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "a road that does not want to be walked on.", grow=[("blade", "Edge{k}", 0.3, (1.0, 0.0, -0.3), 5.0)], thorns=["Seam{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wide as a door and long as a hall.", grow=[("prop", "Edge{k}", 0.3, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the far end of it is still in the last room.", grow=[("thread", "Feeler{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Arthropleura",
    "premise": "It is a carpet with somewhere to be.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Arthropleura (Arthropleura armata)", "kept": ["plate after three-lobed plate", "a fringe of short limbs", "broad and very flat"],
              "changed": ["twelve plates, not thirty", "no up: two faces the same", "a sting at the last plate"], "vessel": "no hull is a moving floor"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 1.4, "feel": "Pour yourself along. The back of you is still turning the last corner."},
}
