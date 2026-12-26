"""The HornWeaver: a small spider with a hard shiny shield of a back, and out of the back of the shield two enormous curved horns, longer than all the rest of it.

THE REAL ANIMAL (Macracantha arcuata): the horns do nothing for the web. They are there to be difficult to swallow.
THE HYPERSEA'S: N = 2, seen from above. The Weaver is all legs; you will not be looking at the legs on this one.

PRISMS: 2 on the horn and 2 on the shield a side, + 1 sting = 9.
MOTION (science): the legs feel along a line one after another; the horns ride behind and barely tremble.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

HORN = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.2, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 19.0], [0, 0, -LONG - 39.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 3.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    front = rib(f"Cap{k}", None, [P(0.3, 6.0), P(3.0, 5.6), P(4.6, 2.6), P(4.4, -1.4), P(2.6, -4.6), P(0.3, -5.4)], (1.6, 1.3), 1.5)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(front, 0.12)[0]] + [P(*q) for q in loop(1.7, 6.6, 0.6, 0.7, 7)], (1.2, 1.2), 0.7)
    fang = rib(f"Barb{k}", f"Cap{k}", [K.along(front, 0.10)[0], P(1.6, 8.4), P(0.6, 9.8)], (1.0, 0.5), 1.2, sway=FORE)
    shield = rib(f"Shield{k}", "Core", [P(0.3, -5.8), P(5.0, -5.0), P(10.6, -6.4), P(13.6, -10.6), P(12.8, -16.0), P(8.4, -20.0), P(0.3, -21.6)], (1.9, 1.4), 1.8)
    horn = rib(f"Horn{k}", f"Shield{k}", [K.along(shield, 0.62)[0], P(18.0, -20.0), P(23.4, -28.0), P(25.6, -38.0), P(23.6, -48.0), P(17.6, -56.0), P(10.0, -60.6)], (2.6, 1.0), 2.2, sway=HORN)
    limbs += [front, lamp, fang, shield, horn]
    inner = rib(f"Ridge{k}", f"Horn{k}", [K.along(horn, 0.02)[0], P(14.6, -20.6), P(19.8, -29.0), P(21.8, -38.4), P(20.4, -47.0), P(16.4, -54.4)], (1.3, 0.8), 2.2, sway=HORN)
    limbs.append(inner)
    membranes.append(K.web(horn, inner, 2))
    for j, (r, z) in enumerate(((4.4, -9.0), (8.8, -10.4), (4.8, -14.2), (9.0, -15.4))):          # dimples in two rows
        limbs.append(rib(f"Pit{k}_{j}", f"Shield{k}", [K.along(shield, 0.30 + 0.12 * j)[0], P(r + 1.2, z)] + [P(r + 1.2 * math.cos(i * 1.05), z + 1.2 * math.sin(i * 1.05)) for i in range(1, 7)], (0.8, 0.8), 1.4))
    limbs.append(rib(f"Spike{k}", f"Shield{k}", [K.along(shield, 0.33)[0], P(15.4, -5.6), P(17.0, -3.4)], (1.4, 0.5), 1.5))
    for j, (s, pts) in enumerate(((0.20, ((8.6, 8.6), (11.0, 14.0), (9.0, 17.0))), (0.32, ((11.6, 6.6), (17.6, 11.0), (20.6, 9.0))), (0.48, ((9.6, 0.6), (15.0, -0.4), (18.6, -4.0))), (0.62, ((9.0, -2.6), (17.6, -6.0), (24.0, -14.0))))):          # thin stilts
        limbs.append(rib(f"Stilt{k}_{j}", f"Cap{k}", [K.along(front, s)[0]] + [P(*q) for q in pts], (1.1, 0.5), 2.0, sway=FORE if j % 2 else HIND))
    prisms += K.plates(horn, (0.30, 0.56), (0.5, 1.7, 3.8)) + K.plates(shield, (0.44, 0.76), (0.5, 1.6, 3.2))
membranes += [K.web("Shield0", "Shield1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 38.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Pit{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "two long curves, and something small at the front.", grow=[("stream", "Horn{k}", 0.75, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "swallow it. It would like to see you try.", grow=[("blade", "Shield{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Horn{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a shield with a very long opinion.", grow=[("prop", "Shield{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the horns arrive later than the spider.", grow=[("thread", "Horn{k}", 0.55, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "HornWeaver",
    "premise": "A small polite spider, and then the horns. They are not for anything. They are for you.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Curved spiny orb weaver (Macracantha arcuata)", "kept": ["two huge curved horns", "a hard dimpled shield", "small thin legs"],
              "changed": ["no up: two faces the same", "a sting between the horns"], "vessel": "no hull is this hard to swallow"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Careful in front, wide behind. Remember the horns when you turn round."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
