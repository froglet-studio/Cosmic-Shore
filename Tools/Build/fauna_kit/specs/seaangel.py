"""The SeaAngel: a clear body like a drop drawn out to a point, two short broad flaps that row it along, two little horns on a round cap, and everything it has inside it showing through.

THE REAL ANIMAL (Clione limacina): a snail that gave up its shell and learned to fly under the ice.
THE HYPERSEA'S: N = 2, seen from the front with the flaps out. The Squid is all arms and the Siphon is a rope; this is a bell with sleeves.

PRISMS: 2 on the flap and 2 on the flank a side, + 1 sting = 9.
MOTION (science): the flaps scull in a figure of eight; the body only follows.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

ROW = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.35, "pow": 1.2}
S = 9.5
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.16 * r)
    cap = rib(f"Cap{k}", None, [P(2.0, 7.6), P(4.4, 9.0), P(5.4, 12.0), P(4.6, 15.4), P(2.4, 17.4), P(0.3, 17.8)], (1.5, 1.2), 1.4)
    horn = rib(f"Horn{k}", f"Cap{k}", [K.along(cap, 0.62)[0], P(4.6, 19.0), P(5.2, 22.4), P(3.4, 19.4), K.along(cap, 0.78)[0]], (1.0, 0.7), 1.3, sway=FORE)
    side = rib(f"Side{k}", None, [P(2.0, 7.6), P(3.2, 5.4), P(6.0, 1.6), P(8.4, -5.0), P(9.0, -13.0), P(7.8, -23.0), P(5.4, -33.0), P(2.6, -43.0), P(0.4, -51.0)], (1.5, 0.9), 2.2)
    limbs += [cap, horn, side]
    lead = rib(f"Sleeve{k}", f"Side{k}", [K.along(side, 0.13)[0], U(11.0, 4.6), U(17.0, 5.8), U(22.4, 3.6), U(25.4, -1.6)], (1.6, 0.9), 2.0, sway=ROW)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.27)[0], U(11.6, -8.0), U(17.4, -10.0), U(22.6, -8.0), U(25.4, -2.4)], (1.1, 0.8), 2.0, sway=ROW)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    for j, (s, r, z) in enumerate(((0.35, 12.0, -4.0), (0.60, 17.6, -4.6), (0.80, 22.0, -2.6))):          # muscle bands across the flap
        q = K.rz(K.along(lead, s)[0])
        limbs.append(rib(f"Band{k}_{j}", f"Sleeve{k}", [K.along(lead, s)[0], U((q[0] + r) / 2 + 0.6, (q[1] + S + z) / 2), U(r, z)], (0.7, 0.6), 2.2, sway=ROW))
    heart = rib(f"Inner{k}", "Core", [P(0.4, 1.6), P(3.4, 0.4), P(4.6, -5.0), P(4.2, -12.0), P(2.4, -18.0), P(0.4, -20.0)], (1.3, 1.1), 1.8)
    coil = rib(f"Coil{k}", f"Inner{k}", [K.along(heart, 0.30)[0], P(2.4, -5.6), P(1.4, -8.4), P(2.8, -10.4), P(1.4, -13.0), P(2.0, -15.4)], (0.8, 0.7), 1.5)
    limbs += [heart, coil]
    prisms += K.plates(lead, (0.42, 0.80), (0.5, 1.5, 3.4)) + K.plates(side, (0.42, 0.62), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 3), K.web("Cap0", "Cap1", 2), K.web("Inner0", "Inner1", 2)]
prisms.append(K.sting(tail, -LONG - 13.6, 5.0))
SKIN = ["Horn{k}", "Coil{k}"] + [f"Band{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a small bell, going up.", grow=[("stream", "Sleeve{k}", 0.95, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "angels are predators. Ask a snail.", grow=[("blade", "Side{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Sleeve{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a lamp somebody filled with water.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "nothing to hide and nowhere to hide it.", grow=[("thread", "Hem{k}", 0.9, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "SeaAngel",
    "premise": "A clear little bell with sleeves, rowing up through the dark. Everything it ate today is on show.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 1.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea angel (Clione limacina)", "kept": ["two short rowing flaps", "two little horns", "the insides showing through"],
              "changed": ["two mirrored faces", "a sting at the point"], "vessel": "no hull is see-through"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Row, drift, row. It climbs better than it dives, and it never hurries."},
}
