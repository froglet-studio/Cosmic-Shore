"""The Apteryx: the kiwi, a round bird in a coat of hair, with a bill as long as the rest of it.

THE REAL ANIMAL (Apteryx mantelli): no wings to speak of and no tail at all. The nostrils are at the very end of the bill.
THE HYPERSEA'S: N = 2, seen from above. A pear of loose hair, two very stout legs, and one long straight bill.

PRISMS: 4 down the coat a side (8) + 1 on each leg (2) + 1 sting = 11.
MOTION (science): the legs stride by turns, long for its size; the coat swings and the bill probes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

STRIDE = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.4}
HAIR = {"dir": [1, 0, 0.4], "amp": 2.2, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 6.4), P(6.4, 6.6), P(8.6, 1.6), P(7.4, -3.6), P(4.6, -7.4)], (2.0, 1.7), 1.6)
    limbs.append(face)
    bill = rib(f"Bill{k}", None, [P(1.8, 6.4), P(1.5, 12.0), P(1.1, 20.0), P(0.3, 27.4)], (1.2, 1.0), 2.2)          # the bill, as far as the law lets it lead
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.35)[0]] + [P(*q) for q in loop(5.6, 2.4, 1.3, 1.3, 7)], (1.2, 1.2), 0.9)
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.98)[0], P(5.4, -13.0), P(13.0, -20.0), P(18.0, -31.0), P(17.6, -41.0), P(12.0, -48.6), P(3.0, -50.4), P(0.3, -50.4)], (2.2, 1.9), 1.9)          # a pear
    limbs += [bill, lamp, side]
    for j in range(7):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-10.0, -16.0, -22.0, -28.0, -34.0, -40.0, -45.0)[j] - S, 0.92, (1.3, 1.3), 2.6))
    for j in range(13):          # hair, hanging back off the pear all the way round
        t = 0.10 + 0.066 * j
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        out = 4.0 * (1.0 - j / 12.0) + 0.4
        limbs.append(rib(f"Tuft{k}_{j}", f"Side{k}", [q, P(r0 + out, z0 - 3.6), P(r0 + out * 0.9, z0 - 8.4)], (1.3, 0.6), 2.2, sway=HAIR))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -19.0, -LONG + 1.0, step=3.0))
    leg = rib(f"Shank{k}", f"Side{k}", [K.along(side, 0.60)[0], P(24.0, -47.0), P(24.0, -57.0)], (4.4, 2.6), 1.8, sway=STRIDE)          # a very stout leg
    limbs.append(leg)
    for j, (r, z) in enumerate(((18.0, -70.0), (25.0, -73.0), (32.0, -70.0))):
        limbs.append(rib(f"Toe{k}_{j}", f"Shank{k}", [K.along(leg, 0.98)[0], P((24.0 + r) / 2, (-57.0 + z) / 2 - 0.6), P(r, z)], (2.2, 0.7), 1.9, sway=STRIDE))
    prisms += K.plates(side, (0.22, 0.36, 0.50, 0.76), (0.5, 1.8, 4.0)) + K.plates(leg, (0.50,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Tuft{{k}}_{j}" for j in range(13)]
FORMS = {
    "Time": K.form(limbs, N, "out of the hedge, across, and into the other hedge.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it has never needed wings, and here is why.", grow=[("blade", "Shank{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder. The coat still fits.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the bill has found something. The bird will be told.", grow=[("thread", "Toe{k}_1", 0.7, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Apteryx",
    "premise": "It smells you coming, from the far end of its own nose.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 19.8,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Kiwi (Apteryx mantelli)", "kept": ["a very long straight bill", "a pear of loose hair, no wings and no tail", "two stout legs with three toes"],
              "changed": ["no up: two faces the same", "a sting where it has no tail"], "vessel": "no hull wears hair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Nose first. Stamp off sideways."},
}
