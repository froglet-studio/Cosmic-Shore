"""The Comet: a hummingbird with a tail three times as long as the rest of it, two banded ribbons in a fork.

THE REAL ANIMAL (Sappho sparganurus, the red-tailed comet): a tiny body, a straight needle, short blurred wings and a long deep fork of a tail, every feather tipped dark so that it looks banded.
THE HYPERSEA'S: N = 2, seen from above. It was a three-bladed sketch; it keeps its ten prisms, and a sting on each ribbon.

PRISMS: 1 on the wing, 3 down the ribbon, a side (8) + a sting on each ribbon (2) = 10.
MOTION (science): the wings beat in a figure of eight, far too fast to see; the ribbons follow late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 17.0
STROKE = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.35, "pow": 1.6}
SWING = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.6, "pow": 1.8}


def loop(r, z, rr, rz, n=8):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -12.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=2.2)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 4.4), P(1.8, 3.8), P(3.0, 1.2), P(3.0, -1.8), P(2.0, -5.0)], (1.1, 0.9), 1.3)
    needle = rib(f"Needle{k}", f"Crown{k}", [K.along(crown, 0.40)[0], P(0.6, 7.0), P(0.5, 12.0), P(0.2, 17.6)], (0.7, 0.4), 1.8)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.60)[0]] + [P(*q) for q in loop(1.9, 1.4, 0.7, 0.8)], (0.9, 0.9), 0.7)
    throat = rib(f"Throat{k}", "Core", [P(0.5, -3.4), P(2.4, -4.4), P(3.4, -6.4), P(1.8, -8.0), P(0.5, -8.6)], (1.4, 1.3), 1.1)
    side = rib(f"Side{k}", "Core", [P(0.6, -5.0), P(3.6, -6.8), P(4.2, -10.6), P(3.0, -15.0), P(0.6, -LONG + 0.2)], (1.1, 0.8), 1.7)
    lead = rib(f"Pinion{k}", "Core", [P(0.6, -6.2), U(5.0, -3.0), U(10.0, -1.8), U(18.0, -5.0), U(24.0, -11.0), U(27.0, -17.0)], (1.2, 0.4), 2.0, sway=STROKE)
    hem = [P(0.6, -10.6)]
    for r, z in ((5.0, -9.6), (9.0, -9.6), (13.0, -11.2), (17.0, -13.4), (21.0, -15.6)):
        hem += [U(r, z - 1.6), U(r + 2.0, z - 0.5)]
    rear = rib(f"Strake{k}", "Core", hem + [U(26.6, -17.6)], (0.7, 0.4), 2.0, sway=STROKE)
    limbs += [crown, needle, lamp, throat, side, lead, rear]
    membranes.append(K.web(lead, rear, 4))
    outer = [P(0.6, -LONG + 2.4), P(3.6, -LONG - 2.0)]
    inner = [P(0.4, -LONG + 0.4), P(1.0, -LONG - 5.0)]
    for j in range(6):                                                             # the ribbon: feather ends stepped down it
        z = -LONG - 9.0 - 8.4 * j
        r = 4.8 + 1.55 * j
        outer += [P(r + 1.5, z), P(r + 0.5, z - 1.6)]
        inner += [P(r - 3.2 + 0.12 * j, z - 1.0)]
    end = (14.6, -LONG - 60.0)
    outer = rib(f"Ribbon{k}", "Core", outer + [P(*end)], (1.1, 0.5), 2.6, sway=SWING)
    inner = rib(f"Lining{k}", "Core", inner + [P(*end)], (0.8, 0.5), 2.6, sway=SWING)
    limbs += [outer, inner]
    membranes.append(K.web(outer, inner, 3))
    tip = K.grown(f"Point{k}", f"Ribbon{k}", [P(*end), P(15.0, -LONG - 62.6), P(15.2, -LONG - 65.0)], girth=(0.4, 0.1), design="spar", section=2, step=1.4, sway=SWING)
    limbs.append(tip)
    prisms += K.plates(lead, (0.58,), (0.5, 1.4, 3.0)) + K.plates(outer, (0.30, 0.54, 0.78), (0.5, 1.6, 3.6))
    prisms.append({"name": f"Sting{k}", "spindle": f"Point{k}", "kind": "danger", "role": "stinger", "at": K.along(tip, 1.0)[0], "size": [0.5, 0.5, 5.0], "axis": [0.0, 0.0, -1.0]})
membranes += [K.web("Throat0", "Throat1", 2), K.web("Side0", "Side1", 3)]
SKIN = ["Strake{k}", "Side{k}", "Crown{k}", "Needle{k}", "Lamp{k}", "Throat{k}", "Lining{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the dive in front of somebody it likes.", grow=[("stream", "Ribbon{k}", 0.97, (0.3, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "four grams, and it will fight you for the flower.", grow=[("blade", "Side{k}", 0.55, (1.0, 0.0, -0.5), 6.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "full of sugar before the cold night.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.3), 5.0)]),
    "Space": K.form(limbs, N, "hanging in front of one flower on a whole mountain.", grow=[("thread", "Ribbon{k}", 0.60, (0.6, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Comet",
    "premise": "A tiny body, a needle, a blur of wings, and behind it two banded ribbons three times as long as all the rest. It is for being gone, and the tail still passing.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 3.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sappho sparganurus (red-tailed comet, a hummingbird)", "kept": ["the long banded fork", "the straight needle", "short blurred wings"],
              "changed": ["a sting on each ribbon", "two identical faces, no up"], "vessel": "no hull is a comet"},
    "possession": {"top_speed": 44.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 2.4, "feel": "Stops dead, then is somewhere else. The ribbons arrive after it."},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
}
