"""The Drongo: the racket-tailed drongo, a black bird followed everywhere by two smaller ones that turn out to be its tail.

THE REAL ANIMAL (Dicrurus paradiseus): the two outer tail feathers are bare wire with a twisted paddle at the end. It copies the alarm calls of other birds and eats what they drop.
THE HYPERSEA'S: N = 2, seen from above. A tufted head, pointed wings, a forked tail, and from its corners two long bare wires each ending in a paddle.

PRISMS: 4 along each wing (8) + 1 on the flank a side (2) + 1 sting = 11.
MOTION (science): the bird turns; the paddles find out about it a moment later.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 8.0, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [1, 0, 0.2], "amp": 7.0, "waves": 0.6, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 11.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 9.4), P(5.0, 11.0), P(5.4, 15.0), P(3.2, 19.0), P(1.8, 23.0), P(0.3, 25.6)], (1.9, 1.2), 1.5)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.36)[0]] + [P(*q) for q in loop(6.2, 15.0, 1.3, 1.5, 7)], (1.2, 1.2), 0.9)
    side = rib(f"Side{k}", None, [P(1.6, 9.4), P(4.4, 5.0), P(6.4, -2.0), P(9.4, -9.0), P(9.0, -19.0), P(6.0, -31.0), P(3.0, -40.0)], (2.1, 1.7), 1.8)
    limbs += [face, lamp, side]
    for j in range(2):          # a tuft
        limbs.append(rib(f"Plume{k}_{j}", f"Face{k}", [K.along(face, 0.56 - 0.10 * j)[0], P(7.0 + j, 21.0 - 1.5 * j), P(11.0 + 2.0 * j, 19.0 - 3.0 * j)], (1.1, 0.5), 1.8))
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (0.0, -10.0, -20.0, -31.0)[j] - S, 0.85, (1.2, 1.2), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -12.0, -LONG + 15.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.13 * r)
    wing = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.32)[0], U(18.0, 2.0), U(30.0, 3.0), U(43.0, -4.0), U(54.0, -14.0)], (2.8, 1.0), 2.5, sway=BEAT)
    limbs.append(wing)
    for j in range(7):
        t = 0.05 + 0.148 * j
        q = K.along(wing, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        o = j / 6.0
        limbs.append(rib(f"Vane{k}_{j}", f"Span{k}", [q, U(r0 + 0.6 + 2.6 * o, z0 - 9.0 + 1.0 * o), U(r0 + 0.4 + 5.6 * o, z0 - 18.0 + 4.0 * o)], (1.8, 0.8), 3.7, sway=BEAT))
    membranes += [K.web(f"Vane{k}_{j}", f"Vane{k}_{j + 1}", 2) for j in range(6)]
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.98 - 0.03 * j)[0], P(2.4 + 7.2 * j, -50.0), P(3.0 + 12.0 * j, -62.0 - 4.0 * j)], (1.6, 1.2), 2.4, sway=SWING) for j in range(2)]          # the fork
    limbs += fan
    membranes += [K.web(f"Fan{k}_{j}", f"Fan{k}_{j + 1}", 3) for j in range(1)]
    wire = rib(f"Wire{k}", f"Fan{k}_1", [K.along(fan[1], 0.98)[0], P(20.0, -78.0), P(25.0, -92.0), P(27.0, -106.0)], (0.8, 0.8), 3.2, sway=TRAIL)          # bare wire
    limbs.append(wire)
    q = K.along(wire, 0.98)[0]
    pa = [rib(f"Paddle{k}_{i}", f"Wire{k}", [q, P(27.0 + 6.4 * s, -111.0), P(27.6 + 7.4 * s, -119.0), P(28.6 + 3.4 * s, -127.0), P(29.0, -130.0)], (1.7, 1.2), 3.0) for i, s in enumerate((-1.0, 1.0))]          # and a paddle
    mid = rib(f"Quill{k}", f"Wire{k}", [q, P(27.6, -118.0), P(28.8, -128.6)], (0.9, 0.6), 2.4)
    limbs += pa + [mid]
    membranes += [K.web(f"Paddle{k}_{i}", f"Quill{k}", 2) for i in range(2)]
    prisms += K.plates(wing, (0.20, 0.40, 0.60, 0.80), (0.5, 1.9, 4.0)) + K.plates(side, (0.62,), (0.5, 1.8, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Quill{k}"] + [f"Vane{{k}}_{j}" for j in range(7)] + [f"Plume{{k}}_{j}" for j in range(2)] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Fan{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "you are being followed. So is it.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it just did your voice.", grow=[("blade", "Fan{k}_1", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Plume{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "two paddles and nowhere to row.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the tail will be along shortly.", grow=[("thread", "Paddle{k}_0", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Drongo",
    "premise": "It can do every alarm call in the forest and it means none of them.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greater racket-tailed drongo (Dicrurus paradiseus)", "kept": ["two bare tail wires, each ending in a paddle", "a tuft over the bill", "a forked tail"],
              "changed": ["no up: two faces the same", "a sting between the two wires"], "vessel": "no hull tows paddles"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Turn hard, and let the paddles catch up."},
}
