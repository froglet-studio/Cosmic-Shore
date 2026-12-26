"""The Spoonwing: a lacewing with broad front wings, and in place of hind wings two very long thin ribbons, each ending in a dark spoon.

THE REAL ANIMAL (Nemoptera bipennis): it dances up and down over dry grass at dusk with its ribbons trailing.
THE HYPERSEA'S: N = 2, seen from above. The Swallow has a forked tail; these are wings that forgot to be wings.

PRISMS: 2 on the front wing, 1 on the spoon and 1 on the body a side, + 1 sting = 9.
MOTION (science): the front wings row; the ribbons follow a long beat behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.1, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [1, 0.4, 0], "amp": 5.0, "waves": 0.7, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 41.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 2.6), P(2.8, 4.6), P(2.0, 7.4), P(0.8, 10.6), P(0.2, 11.2)], (1.4, 1.1), 1.3)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.26)[0]] + [P(*q) for q in loop(3.9, 5.0, 1.0, 1.1, 8)], (1.4, 1.4), 0.8)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.45)[0], P(6.0, 9.6), P(11.0, 11.4), P(15.4, 10.8)], (0.7, 0.5), 1.8, sway=FORE)
    side = rib(f"Side{k}", None, [P(1.8, 2.6), P(4.2, 0.0), P(4.4, -5.0), P(2.8, -10.0), P(2.6, -18.0), P(1.8, -26.0), P(0.5, -30.0)], (1.4, 1.0), 1.7)
    limbs += [cap, lamp, feel, side]
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.12)[0], P(12.0, 0.4), P(21.0, -0.4), P(29.0, -3.8), P(32.0, -8.6)], (1.4, 0.8), 2.2, sway=WING)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.26)[0], P(10.0, -11.0), P(18.0, -15.0), P(26.0, -15.0), P(32.0, -8.6)], (0.9, 0.7), 2.2, sway=WING)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    for j, (s, sb) in enumerate(((0.34, 0.36), (0.56, 0.56), (0.76, 0.76))):          # cross bands of the wing
        p, q = K.along(lead, s)[0], K.along(hem, sb)[0]
        limbs.append(rib(f"Band{k}_{j}", f"Sail{k}", [p, [MID(p, q)[0], MID(p, q)[1], MID(p, q)[2] - 1.0], [q[i] * 0.94 + p[i] * 0.06 for i in range(3)]], (1.0, 0.9), 2.0, sway=STILL))
    ribbon = rib(f"Ribbon{k}", f"Side{k}", [K.along(side, 0.32)[0], P(7.6, -14.0), P(11.0, -24.0), P(12.6, -36.0), P(15.6, -47.0)], (1.2, 1.0), 2.2, sway=TRAIL)
    spoon = rib(f"Spoon{k}", f"Ribbon{k}", [P(15.6, -47.0), P(13.4, -52.0), P(14.4, -59.0), P(18.8, -63.6), P(21.6, -59.4), P(20.0, -52.0), P(15.6, -47.0)], (1.4, 1.0), 2.0, sway=STILL)
    limbs += [ribbon, spoon]
    limbs.append(rib(f"Keel{k}", f"Spoon{k}", [P(15.6, -47.0), P(17.0, -54.0), P(18.4, -61.0)], (1.2, 1.0), 2.0, sway=STILL))
    for j in range(3):          # bars across the spoon
        z = -52.0 - 3.6 * j
        limbs.append(rib(f"Bar{k}_{j}", f"Keel{k}", [P(16.5 + 0.7 * j, z + 0.4), P(19.4 + 0.5 * j, z - 0.6)], (1.0, 0.9), 1.6, sway=STILL))
    for j, (s, pts) in enumerate(((0.08, ((7.6, 7.6), (9.6, 10.0))), (0.30, ((6.8, -9.6), (7.4, -16.0))))):
        limbs.append(rib(f"Stub{k}_{j}", f"Side{k}", [K.along(side, s)[0]] + [P(*q) for q in pts], (0.8, 0.5), 1.8, sway=HIND))
    prisms += K.plates(lead, (0.58, 0.80), (0.5, 1.5, 3.4)) + K.plates(spoon, (0.62,), (0.5, 1.5, 3.2)) + K.plates(side, (0.62,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 40.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Band{{k}}_{j}" for j in range(3)] + [f"Bar{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "up, and down, and up. That's the dance.", grow=[("stream", "Ribbon{k}", 0.6, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the ribbons are not there to be stepped on.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a small insect towing two canoes.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "dusk, and nobody else about.", grow=[("thread", "Ribbon{k}", 0.9, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Spoonwing",
    "premise": "It has two wings and two ideas about wings. The ideas are three times as long and trail along behind.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spoon-winged lacewing (Nemoptera bipennis)", "kept": ["two long ribbons ending in spoons", "broad banded front wings", "a short beak"],
              "changed": ["no up: two faces the same", "a sting between the ribbons"], "vessel": "no hull tows its own wings"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "It bobs, and the spoons bob after it. Leave room behind you."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
