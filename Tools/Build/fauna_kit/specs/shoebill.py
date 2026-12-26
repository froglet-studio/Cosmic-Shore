"""The Shoebill: a tall grey bird that is mostly bill, a wooden clog with a hook on the end, on broad slow wings.

THE REAL ANIMAL (Balaeniceps rex): it stands without moving for an hour, then falls on a lungfish face first.
THE HYPERSEA'S: N = 2, seen from above. The Pelican has a pouch and the Spoonbill a spoon; this one has a shoe.

PRISMS: 4 along the front of the wing a side, + 1 sting = 9.
MOTION (science): it beats more slowly than almost any bird, and glides between.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 56.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -19.0], [0, 0, -37.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.2, 1, 0], "amp": 9.0, "waves": 0.2, "pow": 1.5}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
VANE = {"dir": [0.3, 1, 0], "amp": 1.8, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 6.6), P(6.2, 4.4), P(6.6, 0.0), P(4.6, -4.0), P(3.6, -8.0)], (1.8, 1.5), 1.6)
    shoe = rib(f"Shoe{k}", f"Cap{k}", [K.along(cap, 0.24)[0], P(6.8, 9.0), P(8.0, 13.0), P(8.4, 19.0), P(6.6, 24.0), P(3.0, 26.0), P(1.8, 28.4), P(0.3, 29.4)], (2.4, 2.0), 1.7)          # wider than the head, and a hook at the toe
    ridge = rib(f"Ridge{k}", "Cap" + str(k), [K.along(cap, 0.05)[0], P(1.4, 12.0), P(1.2, 19.0), P(0.3, 27.4)], (1.3, 1.6), 1.7)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.42)[0]] + [P(*q) for q in loop(5.0, 2.6, 1.6, 1.7, 8)], (1.6, 1.6), 1.1)
    limbs += [cap, shoe, ridge, lamp]
    for j in range(2):          # a tuft at the back of the head
        limbs.append(rib(f"Tuft{k}_{j}", f"Cap{k}", [K.along(cap, 0.86)[0], P(5.2 + 1.2 * j, -8.6 + 1.4 * j), P(6.6 + 1.8 * j, -11.6 + 2.6 * j)], (1.0, 0.4), 1.5, sway=VANE))
    side = rib(f"Side{k}", f"Cap{k}", [P(3.6, -8.0), P(6.6, -14.0), P(9.0, -22.0), P(8.6, -34.0), P(5.4, -44.0), P(3.0, -49.0)], (1.9, 1.4), 2.0)
    limbs.append(side)
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.18)[0], P(17.0, -9.6), P(28.0, -6.0), P(38.0, -8.0), P(47.0, -13.0)], (2.3, 1.4), 2.1, sway=BEAT)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.70)[0], P(15.0, -35.0), P(25.0, -32.0), P(35.0, -28.0), P(43.0, -20.0), P(47.0, -13.0)], (1.1, 0.9), 2.1, sway=BEAT)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 5))
    for j in range(6):          # broad fingers at the end of the wing
        u = 0.20 - 0.24 * j
        p = K.along(lead, 1.0 - 0.075 * j)[0]
        q = [p[0], p[1], p[2]]
        r0 = math.hypot(p[0], p[1])
        L = 19.0 - 0.4 * j
        limbs.append(rib(f"Digit{k}_{j}", f"Sail{k}", [q, P(r0 + L * 0.5 * math.cos(u), p[2] + S + L * 0.5 * math.sin(u)), P(r0 + L * math.cos(u - 0.08), p[2] + S + L * math.sin(u - 0.08))], (1.8, 1.5), 2.0, sway=VANE))
    for j in range(5):          # and square ones along the back of it
        p = K.along(hem, 0.16 + 0.14 * j)[0]
        r0 = math.hypot(p[0], p[1])
        limbs.append(rib(f"Plume{k}_{j}", f"Hem{k}", [p, P(r0 + 0.4, p[2] + S - 4.0), P(r0 + 0.9, p[2] + S - 8.0)], (1.4, 0.9), 1.5, sway=VANE))
    for j in range(3):
        limbs.append(rib(f"Quill{k}_{j}", f"Side{k}", [K.along(side, 0.98 - 0.03 * j)[0], P(2.0 + 2.2 * j, -56.0), P(2.2 + 3.0 * j, -63.0 + 0.8 * j)], (1.5, 1.8), 2.0, sway=STILL))
    prisms += K.plates(lead, (0.26, 0.46, 0.66, 0.86), (0.5, 1.8, 3.9))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2), K.web("Shoe0", "Shoe1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}", "Ridge{k}"] + [f"Digit{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "it has not moved for an hour. Now it has.", grow=[("stream", "Sail{k}", 0.8, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the shoe has an edge, and it closes.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "that is a great deal of bill.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "slow wings, very far apart.", grow=[("thread", "Digit{k}_1", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Shoebill",
    "premise": "It has been staring at you since before you came in.",
    "role": "predator",
    "symmetry": N,
    "lead": 21.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Shoebill (Balaeniceps rex)", "kept": ["a bill like a wooden clog with a hook", "broad fingered wings", "a tuft at the back of the head"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull has a shoe for a face"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.4, "feel": "Long still glides. When you move, move face first."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
