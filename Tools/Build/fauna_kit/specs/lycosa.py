"""The Lycosa: a wolf spider, and she is carrying all of them.

THE REAL ANIMAL (Lycosa): she makes no web. She runs things down. When she has eggs she sews them into a ball and carries the ball behind her, and when the ball begins to move she bites it open, and a hundred children climb up her legs on to her back and hold on. She goes on hunting. If one falls off she stops until it has climbed up again. It lasts a week. They eat nothing. They only hold on.
THE HYPERSEA'S: N = 2. A strong plain spider with two very large eyes in front and eight thick jointed legs, and all over its round back a crowd of small round children.

PRISMS: 1 on each leg (8) + 2 on each side of the back (4) + 1 sting = 13.
MOTION (science): she runs, four legs and then the other four. The children hold on.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -74.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.3, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z - S]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 38.4), P(8.0, 38.0), P(11.0, 30.0), P(13.0, 18.0), P(10.0, 6.0), P(3.0, 1.0), P(12.0, -8.0), P(21.0, -22.0), P(22.0, -38.0), P(14.0, -54.0), P(3.0, -62.0)], (3.0, 2.4), 4.4)
    limbs.append(body)
    prisms += K.plates(body, (0.66, 0.80), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(body, 0.05)[0]] + [P(5.4 - 3.2 * math.cos(q * 2 * math.pi / 7), 33.0 + 3.2 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.2, 2.2), 3.0, normal=out))          # a very large eye
    limbs.append(rib(f"Fang{k}", f"Side{k}", [K.along(body, 0.03)[0], P(5.6, 45.0), P(2.6, 48.0)], (3.0, 0.8), 4.0))
    for i, (x, pts) in enumerate(((0.12, ((25.0, 38.0), (38.0, 46.0), (40.0, 61.0))), (0.17, ((31.0, 26.0), (52.0, 28.0), (64.0, 42.0))), (0.23, ((30.0, 10.0), (50.0, 2.0), (62.0, -12.0))), (0.28, ((27.0, -4.0), (42.0, -26.0), (52.0, -56.0))))):          # eight thick legs
        leg = rib(f"Stride{k}_{i}", f"Side{k}", [K.along(body, x)[0]] + [P(*q) for q in pts], (5.0, 1.2), 5.0, normal=out, sway=dict(RUN, phase=((i + k) % 2) * math.pi))
        limbs.append(leg)
        prisms += K.plates(leg, ((0.20, 0.40, 0.5, 0.5)[i],), (0.5, 1.8, 4.6))
    for i, (r0, up, z0) in enumerate(((5.0, 7.0, -12.0), (13.0, 5.0, -17.0), (5.0, 9.0, -26.0), (15.0, 6.0, -31.0), (5.0, 8.0, -40.0), (14.0, 4.0, -45.0), (4.6, 5.0, -53.0))):          # and all of them
        w = (4.4, 3.4, 4.0, 3.6, 4.4, 3.4, 3.2)[i]
        b = K.along(body, 0.52 + 0.06 * i)[0]
        kid = rib(f"Pup{k}_{i}", f"Side{k}", [b] + [V(r0 + w * math.cos(q * 2 * math.pi / 7), up, z0 + w * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (1.4, 1.4), 3.8, normal=out)
        limbs.append(kid)
        for j, g in enumerate((0.3, 2.6)):          # holding on
            limbs.append(rib(f"Hair{k}_{i}{j}", f"Pup{k}_{i}", [V(r0 + w * math.cos(g), up, z0 + w * math.sin(g)), V(r0 + 2.1 * w * math.cos(g), up - 3.0, z0 + 2.1 * w * math.sin(g))], (0.7, 0.5), 8.0))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fang{k}"] + [f"Pup{{k}}_{i}" for i in range(7)] + [f"Hair{{k}}_{i}{j}" for i in range(7) for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "four legs and then the other four.", grow=[("stream", "Stride{k}_1", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "not with these on my back. Try it.", grow=[("blade", "Stride{k}_1", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "one fell off. Wait.", grow=[("prop", "Side{k}", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a hundred, and she has not slowed down.", grow=[("thread", "Stride{k}_1", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Lycosa",
    "premise": "She is carrying all of them, and she has not slowed down.",
    "role": "predator",
    "symmetry": N,
    "lead": 25.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wolf spider with young on her back (Lycosa)", "kept": ["two very large eyes in front", "eight thick jointed legs", "a crowd of small round children on her back"],
              "changed": ["the children sit on both faces, because there is no back", "a sting behind them"], "vessel": "no hull carries its young"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Four legs, then the other four. Hold on."},
}
K.solid(SPEC)          # drawn flat, then given its thickness
