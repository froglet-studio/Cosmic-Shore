"""The Tomopteris: a worm made of glass that has taken up rowing, with eighteen oars and nobody to call the time.

THE REAL ANIMAL (Tomopteris): a worm that never touches the sea floor. It is clear to the bone, if it had one. Two whiskers as long as the body sweep back from its head. Every pair of paddles ends in two soft leaves. When it is caught it throws yellow sparks from its feet, which almost nobody else in the sea can do.
THE HYPERSEA'S: N = 2. In one plane, a thin clear body with nine forked paddles a side, long at the shoulder and dwindling to nothing down a thread of a tail, and the two whiskers swept back beside them. The paddles stand by turns a little above and a little below, so it is never flat.

PRISMS: 1 on each of five paddles a side (10) + 1 sting = 11.
MOTION (science): a wave of strokes runs from the tail to the head while the body snakes the other way.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, y=0.0, a=a: [u + v for u, v in zip(K.polar(r, a, z - S), K.polar(y, a + math.pi / 2, 0.0))]
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(6.0, 9.0), P(7.0, 14.0), P(3.0, 18.0), P(0.3, 19.0)], (1.9, 1.4), 2.0)
    side = rib(f"Side{k}", None, [P(1.8, 8.4), P(5.0, 2.0), P(6.4, -14.0), P(6.0, -44.0), P(4.4, -74.0), P(2.4, -104.0), P(0.8, -140.0)], (1.9, 1.1), 7.0)
    limbs += [face, side]
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(3.6, 12.6, 1.4, 1.4, 7)], (1.5, 1.5), 1.1))
    limbs.append(rib(f"Whisk{k}", f"Face{k}", [K.along(face, 0.30)[0], P(22.0, 12.0), P(40.0, 2.0), P(49.0, -18.0), P(50.0, -46.0), P(45.0, -78.0), P(36.0, -110.0)], (1.7, 0.4), 7.4, sway={"dir": [0, 1, 0], "amp": 9.0, "waves": 0.6, "pow": 1.8}))          # and the long one
    M = 9
    for j in range(M):          # the paddles: a stalk, and two leaves at the end of it
        u = j / (M - 1.0)
        L = 31.0 * (0.80 + 0.20 * math.sin(math.pi * min(1.0, 3.0 * u))) * (1.0 - 0.80 * u ** 1.5)
        z = -1.0 - 104.0 * u ** 0.92
        root = min((K.along(side, m / 90.0)[0] for m in range(91)), key=lambda p: abs(p[2] + S - z))
        y = (0.26 * L) * (1 if j % 2 else -1)
        r0 = K.rz(root)[0]
        sw = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.2, "pow": 1.2, "phase": -0.75 * j}
        stalk = rib(f"Oar{k}_{j}", f"Side{k}", [root, P(r0 + 0.62 * L, z - 0.16 * L, 0.7 * y)], (2.3 - 1.0 * u, 1.2 - 0.5 * u), 4.4, sway=sw)
        limbs.append(stalk)
        tip = K.along(stalk, 1.0)[0]
        fork = [rib(f"Leaf{k}_{j}_{i}", f"Oar{k}_{j}", [tip, P(r0 + (1.0 - 0.06 * i) * L, z - 0.24 * L + d * 0.20 * L, 1.1 * y)], (1.4 - 0.5 * u, 1.0), 6.0, sway=sw) for i, d in enumerate((1, -1))]          # a fish's tail on every oar
        limbs += fork
        if j < 7:
            membranes.append(K.web(fork[0], fork[1], 2))
        if j < 5:
            prisms += K.plates(stalk, (0.60,), (0.5, 1.8, 4.0 - 0.1 * j))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Leaf{{k}}_{j}_{i}" for j in range(9) for i in range(2)] + [f"Oar{{k}}_{j}" for j in (5, 6, 7, 8)]
FORMS = {
    "Time": K.form(limbs, N, "the whiskers will tell you when it has gone.", grow=[("stream", "Whisk{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "it throws sparks from its feet.", grow=[("blade", "Whisk{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Oar{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "all eighteen oars are on this side.", grow=[("prop", "Side{k}", 0.3, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the stroke has not reached the front yet.", grow=[("thread", "Whisk{k}", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Tomopteris",
    "premise": "It has eighteen oars and nobody to call the time.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tomopteris (a gossamer worm)", "kept": ["two whiskers as long as the body, swept back", "paddles in pairs that end in two leaves", "a clear body that dwindles to a thread"],
              "changed": ["paddles above and below by turns", "a sting at the end of the thread"], "vessel": "no hull rows"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.4, "feel": "Stroke, from the back. Snake."},
}
