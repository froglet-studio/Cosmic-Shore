"""The Fulgora: a lanternfly whose head is a great hollow peanut with a row of false teeth down it, four broad wings, and one huge eye on each back wing.

THE REAL ANIMAL (Fulgora laternaria): the peanut is empty. From the side it is a small crocodile, and that is the point of it.
THE HYPERSEA'S: N = 2, seen from above. The MoonMoth has tails; this one has a nose.

PRISMS: 2 on the front wing, 1 on the back wing and 1 on the body a side, + 1 sting = 9.
MOTION (science): quick flat beats, and the head goes where it is pointed and does not nod.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 34.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -23.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 15.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 2.4), P(5.0, 3.0), P(5.6, 5.6), P(3.8, 8.2), P(3.4, 10.0), P(5.2, 13.0), P(5.4, 16.0), P(3.4, 18.8), P(0.3, 19.8)], (1.6, 1.4), 1.6)          # the peanut
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.14)[0]] + [P(*q) for q in loop(5.6, 3.4, 1.3, 1.4, 8)], (1.5, 1.4), 0.9)
    limbs += [cap, lamp]
    grin = rib(f"Grin{k}", f"Cap{k}", [K.along(cap, 0.30)[0]] + [P(1.5 if j % 2 else 3.6 - 0.1 * j, 7.2 + 1.2 * j) for j in range(9)], (0.9, 0.8), 1.3, sway=STILL)          # the false teeth
    side = rib(f"Side{k}", None, [P(2.2, 2.4), P(6.4, -1.0), P(7.0, -7.0), P(5.8, -13.0), P(5.6, -20.0), P(4.0, -28.0), P(0.4, -33.0)], (1.8, 1.3), 1.9)
    limbs += [grin, side]
    lead = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.10)[0], P(14.0, -0.6), P(24.0, -0.4), P(33.0, -2.8), P(38.0, -8.0), P(37.0, -13.6)], (1.8, 1.0), 2.2, sway=WING)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.30)[0], P(12.0, -8.6), P(22.0, -12.0), P(31.0, -14.6), P(37.0, -13.6)], (1.0, 0.8), 2.2, sway=WING)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    low = rib(f"Low{k}", f"Side{k}", [K.along(side, 0.36)[0], P(13.0, -13.6), P(22.0, -17.4), P(28.0, -23.0), P(28.4, -30.0), P(23.0, -36.0), P(15.0, -36.6), P(9.0, -31.0), K.along(side, 0.62)[0]], (1.5, 1.0), 2.2, sway=WING)
    eye = rib(f"Moon{k}", f"Low{k}", [K.along(low, 0.36)[0]] + [P(*q) for q in loop(20.4, -26.4, 5.0, 5.4, 12)], (1.7, 1.6), 1.8, sway=STILL)
    iris = rib(f"Iris{k}", f"Moon{k}", [K.along(eye, 0.12)[0]] + [P(*q) for q in loop(20.4, -26.4, 2.0, 2.2, 8)], (1.6, 1.6), 1.2, sway=STILL)
    limbs += [low, eye, iris]
    near = rib(f"Near{k}", f"Side{k}", [K.along(side, 0.44)[0], P(10.4, -16.0), P(14.6, -20.6), P(15.0, -26.6), P(14.4, -31.0), P(10.0, -29.4), K.along(side, 0.60)[0]], (0.8, 0.7), 2.4, sway=WING)          # the inner edge the back wing's sheet is hung from
    limbs.append(near)
    membranes.append(K.web(low, near, 3))
    for j in range(4):          # blotches along the front wing
        q, w = K.rz(K.along(lead, 0.26 + 0.16 * j)[0]), K.rz(K.along(hem, 0.34 + 0.16 * j)[0])
        limbs.append(rib(f"Blot{k}_{j}", f"Fore{k}", [K.along(lead, 0.26 + 0.16 * j)[0], P(0.62 * q[0] + 0.38 * w[0] + 1.0, 0.62 * q[1] + 0.38 * w[1] + S), P(0.3 * q[0] + 0.7 * w[0], 0.3 * q[1] + 0.7 * w[1] + S)], (1.3, 1.0), 1.8, sway=STILL))
    for j in range(4):          # a banded body
        z = -13.0 - 4.4 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((5.6, 5.4, 4.8, 3.8)[j], z - 0.8)], (1.2, 1.1), 1.7))
    prisms += K.plates(lead, (0.46, 0.68), (0.5, 1.6, 3.6)) + K.plates(low, (0.46,), (0.5, 1.5, 3.4)) + K.plates(side, (0.60,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Moon{k}", "Near{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Blot{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the head arrives first. By a while.", grow=[("stream", "Fore{k}", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "those are not teeth. Look again. Those are not teeth.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a very large nose with nothing in it.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "four wings, two eyes, and neither of them can see.", grow=[("thread", "Low{k}", 0.5, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Fulgora",
    "premise": "The front half is a crocodile and the back half is an owl. It is an insect, and it eats sap.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.9,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Peanut-headed lanternfly (Fulgora laternaria)", "kept": ["a hollow peanut for a head", "false teeth", "an eye on each back wing"],
              "changed": ["no up: two faces the same", "a sting at the end"], "vessel": "no hull lies with both ends"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Point the nose and go. Open the back wings when something follows you."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
