"""The Sword Bill: a hummingbird with a bill longer than the rest of it put together.

THE REAL ANIMAL (Ensifera ensifera): the only bird whose bill outmeasures its body. It scratches itself with its feet, because it can reach nothing with the other end.
THE HYPERSEA'S: N = 2, seen from above. The Hummingbird is all wings; on this one the heart rides halfway down the sword.

PRISMS: 4 along the front of the wing a side, + 1 sting = 9.
MOTION (science): a very fast short beat, and the sword as still as if it were nailed to the air.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.3, 1, 0], "amp": 9.0, "waves": 0.2, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.4, "waves": 0.2, "pow": 1.4}
VANE = {"dir": [0.3, 1, 0], "amp": 1.8, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    tip_ = rib(f"Sword{k}", None, [P(1.0, 30.0), P(0.9, 40.0), P(0.7, 48.0), P(0.2, 55.0)], (1.2, 0.8), 2.0, sway=STILL)
    hilt = rib(f"Hilt{k}", None, [P(1.0, 30.0), P(1.2, 20.0), P(1.6, 11.0), P(2.6, 7.0)], (1.2, 1.5), 2.0, sway=STILL)
    cap = rib(f"Cap{k}", f"Hilt{k}", [P(2.6, 7.0), P(4.8, 4.0), P(5.2, 0.0), P(3.8, -3.6)], (1.7, 1.5), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.45)[0]] + [P(*q) for q in loop(3.8, 1.8, 1.2, 1.3, 8)], (1.5, 1.4), 1.0)
    side = rib(f"Side{k}", f"Cap{k}", [P(3.8, -3.6), P(6.2, -8.0), P(6.8, -15.0), P(5.2, -23.0), P(2.6, -29.0)], (1.7, 1.4), 1.7)
    limbs += [tip_, hilt, cap, lamp, side]
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.14)[0], P(12.0, -4.6), P(18.0, -4.0), P(28.0, -7.0), P(38.0, -14.0), P(46.0, -24.0)], (1.9, 1.0), 2.0, sway=BEAT)
    limbs.append(lead)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.52)[0], P(12.0, -17.0), P(21.0, -20.6), P(31.0, -25.0), P(41.0, -29.0), P(46.0, -24.0)], (1.1, 0.9), 2.0, sway=BEAT)
    limbs.append(hem)
    membranes.append(K.web(lead, hem, 4))
    for j in range(6):          # the ends of the flight feathers, longer toward the point
        p = K.along(hem, 0.26 + 0.12 * j)[0]
        r0 = math.hypot(p[0], p[1])
        L = 5.0 + 0.9 * j
        u = -1.40 + 0.10 * j
        limbs.append(rib(f"Plume{k}_{j}", f"Hem{k}", [p, P(r0 + L * 0.5 * math.cos(u), p[2] + S + L * 0.5 * math.sin(u)), P(r0 + L * math.cos(u), p[2] + S + L * math.sin(u))], (1.3, 1.1), 1.6, sway=VANE))
    for j in range(4):          # a forked tail
        x = 1.4 + 1.5 * j
        limbs.append(rib(f"Quill{k}_{j}", f"Side{k}", [K.along(side, 0.98 - 0.03 * j)[0], P(x + 1.0, -36.0 - j), P(x * 1.7 + 0.8, -44.0 - 2.4 * j)], (1.3, 1.5), 1.8, sway=STILL))
    prisms += K.plates(lead, (0.34, 0.50, 0.66, 0.82), (0.5, 1.6, 3.7))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Quill{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the point gets there first, by some distance.", grow=[("stream", "Sail{k}", 0.8, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "a sword with a bird on the end of it.", grow=[("blade", "Hilt{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "small and round, a long way back.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wings here, bill there.", grow=[("thread", "Sail{k}", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "SwordBill",
    "premise": "It has never once scratched its own nose.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 25.4,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sword-billed hummingbird (Ensifera ensifera)", "kept": ["a bill longer than its body", "narrow swept wings", "a forked tail"],
              "changed": ["the heart rides on the bill", "a sting past the tail"], "vessel": "no hull is mostly its own nose"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Point it, then go. Everything behind the point follows."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
