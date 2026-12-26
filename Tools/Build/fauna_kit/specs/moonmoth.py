"""The MoonMoth: a great pale moth with feather feelers, an eye on every wing, and hind wings that run out into two very long twisted tails.

THE REAL ANIMAL (Argema mittrei): the tails spin as it flies, and bats bite at those instead.
THE HYPERSEA'S: N = 2, seen from above. The Silkmoth is all wing; half of this one is tail.

PRISMS: 2 on the front wing, 1 on the tail and 1 on the body a side, + 1 sting = 9.
MOTION (science): deep slow wing beats; each tail turns over itself behind.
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 8.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [1, 0.8, 0], "amp": 6.0, "waves": 0.9, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 23.0], [0, 0, -LONG - 47.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 2.4), P(3.4, 4.2), P(3.0, 6.6), P(0.4, 7.8)], (1.6, 1.4), 1.3)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.55)[0], P(5.0, 9.4), P(8.4, 11.0), P(12.0, 10.6)], (1.0, 0.8), 1.5, sway=FORE)
    side = rib(f"Side{k}", None, [P(2.0, 2.4), P(5.0, -0.4), P(5.4, -6.0), P(4.8, -14.0), P(3.6, -21.0), P(0.6, -26.0)], (1.8, 1.4), 1.8)
    limbs += [cap, feel, side]
    for j in range(4):          # the teeth of the feather feelers
        q = K.rz(K.along(feel, 0.26 + 0.19 * j)[0])
        limbs.append(rib(f"Comb{k}_{j}", f"Feeler{k}", [P(q[0], q[1] + S), P(q[0] + 0.7, q[1] + S - 2.4), P(q[0] + 0.1, q[1] + S), P(q[0] + 0.9, q[1] + S + 2.0)], (0.6, 0.4), 1.4, sway=FORE))
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.10)[0], P(12.0, 0.6), P(22.0, -0.2), P(31.0, -2.4), P(35.0, -7.0)], (1.8, 1.0), 2.2, sway=WING)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.30)[0], P(11.0, -11.6), P(20.0, -15.6), P(28.0, -14.0), P(35.0, -6.8)], (1.0, 0.8), 2.2, sway=WING)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    eye = rib(f"Moon{k}", f"Sail{k}", [K.along(lead, 0.54)[0]] + [P(*q) for q in loop(20.6, -6.6, 3.0, 3.0, 10)], (1.5, 1.4), 1.5, sway=STILL)
    low = rib(f"Low{k}", f"Side{k}", [K.along(side, 0.34)[0], P(12.0, -16.0), P(18.6, -21.4), P(17.8, -28.0), P(13.4, -33.0), P(12.4, -42.0), P(15.6, -52.0), P(17.6, -60.0), P(16.6, -67.0), P(13.4, -69.4), P(12.0, -65.0)], (1.4, 0.9), 2.2, sway=TRAIL)          # out round the hind wing and down the tail
    back = rib(f"Inner{k}", f"Side{k}", [K.along(side, 0.62)[0], P(6.4, -24.0), P(8.6, -32.0), P(8.8, -42.0), P(11.4, -52.0), P(13.4, -59.0), P(12.0, -65.0)], (1.0, 0.8), 2.2, sway=TRAIL)
    limbs += [low, back]
    membranes.append(K.web(low, back, 4))
    moon = rib(f"Disc{k}", f"Low{k}", [K.along(low, 0.20)[0]] + [P(*q) for q in loop(12.4, -23.6, 2.4, 2.4, 9)], (1.4, 1.3), 1.5, sway=STILL)
    limbs += [eye, moon]
    for j in range(3):          # the soft bands of a fat body
        z = -9.0 - 5.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((4.9, 4.4, 3.4)[j], z - 0.6)], (1.4, 1.3), 1.6))
    prisms += K.plates(lead, (0.58, 0.80), (0.5, 1.6, 3.6)) + K.plates(low, (0.62,), (0.5, 1.5, 3.4)) + K.plates(side, (0.66,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 46.6, 5.0))
SKIN = ["Moon{k}", "Disc{k}"] + [f"Hoop{{k}}_{j}" for j in range(3)] + [f"Comb{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "one night. Make it a good one.", grow=[("stream", "Low{k}", 0.9, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "bite the tail. Go on. There are two.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a lot of moth, and it never eats.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a pale thing, crossing the dark twice.", grow=[("thread", "Low{k}", 0.7, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "MoonMoth",
    "premise": "It has a week, no mouth and two very long tails. It has decided not to waste any of them.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Comet moth (Argema mittrei)", "kept": ["two long twisted tails", "an eye on every wing", "feather feelers"],
              "changed": ["no up: two faces the same", "a sting between the tails"], "vessel": "no hull has a decoy for a tail"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Deep slow beats. The tails turn after you, and that is where they will bite."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
