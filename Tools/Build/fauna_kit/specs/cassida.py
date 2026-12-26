"""The Cassida: a tortoise beetle, a small spotted beetle in the middle of a wide clear shield with a rim all the way round, so that only the ends of its feelers and feet show past the edge.

THE REAL ANIMAL (Charidotella, Aspidimorpha): it pulls everything in, sits down and becomes a drop of gold.
THE HYPERSEA'S: N = 2, seen from above. The Shieldbug is a shield with corners; this one is a coin.

PRISMS: 4 round the rim a side, + 1 sting = 9.
MOTION (science): the shield never bends; twelve small toes patter under it.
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

STEP = {"dir": [0.3, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.4, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 25.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
MIDZ = -12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    ring_ = lambda R, u, a=a: K.polar(R * 1.06 * math.sin(u), a, MIDZ + R * math.cos(u) - S)
    rim = rib(f"Rim{k}", "Core", [[0, 0, -2.6]] + [ring_(21.0, u) for u in [0.02] + [math.pi * j / 14 for j in range(1, 14)] + [math.pi - 0.02]], (1.9, 1.5), 2.2)          # the edge of the shield
    dome = rib(f"Case{k}", None, [P(2.0, 2.4), P(6.4, 1.0), P(10.4, -4.0), P(11.8, -11.0), P(10.6, -18.0), P(6.6, -23.6), P(0.4, -25.6)], (1.8, 1.4), 1.9)          # the beetle inside it
    limbs += [rim, dome]
    membranes.append(K.web(rim, dome, 3))
    for j in range(9):          # the clear edge is ribbed like a fan
        s = 0.10 + 0.80 * j / 8
        c = K.along(dome, s)[0]
        q = K.rz(c)
        u = math.atan2(q[0] / 1.06, q[1] - MIDZ + S)
        limbs.append(rib(f"Spoke{k}_{j}", f"Case{k}", [c, ring_(20.2, u)], (0.8, 0.7), 2.4, sway=STILL))
    collar = rib(f"Collar{k}", f"Case{k}", [K.along(dome, 0.26)[0], P(6.0, -4.6), P(0.3, -7.0)], (1.4, 1.2), 1.7)
    seam = rib(f"Seam{k}", "Core", [P(0.3, -7.0), P(0.5, -16.0), P(0.3, -24.6)], (0.9, 0.9), 2.2)
    limbs += [collar, seam]
    for j, (r, z, w) in enumerate(((5.6, -10.6, 2.0), (6.4, -16.8, 1.9), (3.0, -20.6, 1.4))):          # gold spots
        limbs.append(rib(f"Spot{k}_{j}", "Core", [[0, 0, z - S], P(r - w, z)] + [P(r - w * math.cos(u * 0.9), z + w * math.sin(u * 0.9)) for u in range(1, 8)], (0.9, 1.6), 1.6, sway=STILL))
    for j, u in enumerate((0.26, 0.44)):          # feelers and toes that show past the edge
        q = ring_(20.6, u)
        if j == 0:
            p, e = K.rz(q), K.rz(ring_(27.0, 0.36))
            limbs.append(rib(f"Feeler{k}", f"Rim{k}", [q, P(p[0] + 2.4, p[1] + S + 2.4), P(e[0] + 1.6, e[1] + S - 0.6)], (1.0, 0.9), 1.5, sway=FORE))
    for j, u in enumerate((1.05, 1.62, 2.25)):
        q, e, g = ring_(20.8, u), ring_(25.4, u + 0.02), ring_(27.0, u + 0.16)
        limbs.append(rib(f"Toe{k}_{j}", f"Rim{k}", [q, e, g], (1.5, 0.8), 1.6, sway=dict(STEP, phase=0.33 * j)))
    prisms += K.plates(rim, (0.43, 0.58, 0.72, 0.87), (0.5, 1.7, 3.8))
membranes += [K.web("Case0", "Case1", 2)]
prisms.append(K.sting(tail, -LONG - 24.6, 5.0))
SKIN = ["Seam{k}", "Collar{k}"] + [f"Spot{{k}}_{j}" for j in range(3)] + [f"Spoke{{k}}_{j}" for j in range(9)]
FORMS = {
    "Time": K.form(limbs, N, "a coin, in a hurry.", grow=[("stream", "Feeler{k}", 0.8, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "feet in. Head in. Nobody home.", grow=[("blade", "Case{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Rim{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "round, and heavier than it looks.", grow=[("prop", "Case{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a clear edge, and the dark coming through it.", grow=[("thread", "Toe{k}_1", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Cassida",
    "premise": "You can see right through the edge of it, and it hopes that you will.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.2,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Golden tortoise beetle (Charidotella sexpunctata)", "kept": ["a clear round shield", "gold spots", "only its toes show"],
              "changed": ["no up: two faces the same", "a sting past the rim"], "vessel": "no hull hides under its own window"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Patter along, and sit down flat when anything looks at you."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
