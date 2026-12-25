"""The SeaDragon: a thin pipe of a snout, a ringed body, and leaves growing off it everywhere until it might be weed.

THE REAL ANIMAL (Phycodurus eques): kin to the seahorse, laid flat; long flat lobes on stalks along the head, back, belly and tail; only the small fins behind the neck move.
THE HYPERSEA'S: N = 2, seen from above, drifting.

PRISMS: 3 on the ringed flank, 3 on the leaves = 6 a side, + 1 sting = 13.
MOTION (science): it does not swim, it is carried; the leaves sway in turn from front to back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 48.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.7, 0.2), design="spar", step=3.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    pipe = rib(f"Pipe{k}", None, [P(0.3, -1.8), P(0.3, 16.0), P(2.2, 15.4), P(1.4, 12.6), P(1.3, 6.0), P(2.8, 2.6), P(3.8, -1.4), P(2.6, -5.0), P(1.8, -9.0)], (0.9, 0.8), 1.7)
    lamp = rib(f"Lamp{k}", f"Pipe{k}", [K.along(pipe, 0.74)[0]] + [P(*q) for q in loop(2.4, -0.6, 0.8, 0.8, 7)], (0.9, 0.9), 0.7)
    side = rib(f"Side{k}", "Core", [P(0.5, -7.0), P(2.6, -10.0), P(5.4, -17.0), P(5.8, -24.0), P(4.0, -32.0), P(2.8, -40.0), P(2.0, -LONG), P(1.2, -LONG - 14.0), P(0.4, -LONG - 27.0)], (1.1, 0.5), 2.2)
    limbs += [pipe, lamp, side]
    for j in range(7):          # the rings of its armour
        z = -12.0 - 5.0 * j
        t = min((s / 200 for s in range(201)), key=lambda s: abs(K.along(side, s)[0][2] - z))
        q = K.along(side, t)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Band{k}_{j}", f"Side{k}", [q, P(r * 0.5, z + 0.9), P(0.5, z + 0.2)], (0.6, 0.5), 1.8))
    leaves = []
    for j, (t, r, z, big) in enumerate(((0.02, 8.6, 1.0, 0.72), (0.20, 16.0, -6.0, 1.0), (0.34, 20.0, -21.0, 1.15), (0.50, 15.6, -36.0, 1.0), (0.68, 12.6, -52.0, 0.9), (0.85, 8.6, -66.0, 0.72))):          # stalk, then a lobe that splits in three
        base = pipe if j == 0 else side
        q = K.along(base, 0.88 if j == 0 else t)[0]; r0, z0 = math.hypot(q[0], q[1]), q[2]
        d = math.hypot(r - r0, z - z0); ur, uz = (r - r0) / d, (z - z0) / d
        X = lambda f, g, a=a: K.lifted(r + ur * f * big - uz * g * big, a, z + uz * f * big + ur * g * big, 0.10 * r)
        sw = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.3, "pow": 1.4, "phase": 0.9 * j}
        stem = rib(f"Stalk{k}_{j}", base["name"], [q, P(0.5 * (r0 + r) - uz * 0.8, 0.5 * (z0 + z) + ur * 0.8), X(0.0, 0.0)], (0.9, 0.6), 2.0, sway=sw)
        limbs.append(stem)
        lobes = []
        for m, line in enumerate((((2.6, 2.0), (6.6, 5.4), (11.0, 7.6), (8.2, 3.6), (4.4, 1.0)), ((3.6, 1.2), (8.6, 1.6), (13.4, 0.2), (8.4, -1.2), (3.6, -1.0)), ((2.6, -2.0), (5.8, -5.8), (9.4, -9.0), (7.8, -4.4), (4.2, -1.2)))):
            lobes.append(rib(f"Leaf{k}_{j}_{m}", f"Stalk{k}_{j}", [X(0.0, 0.0)] + [X(*g) for g in line] + [X(0.6, 0.0)], (1.0, 0.8), 1.9, sway=sw))
        limbs += lobes; leaves.append(lobes)
    wing = rib(f"Fin{k}", "Core", [P(0.6, -9.0), P(5.4, -7.6), P(7.0, -9.8), P(5.8, -12.0), P(0.6, -11.6)], (0.7, 0.6), 1.4, sway=FORE)
    limbs.append(wing)
    prisms += K.plates(side, (0.18, 0.30, 0.46), (0.5, 1.5, 3.2)) + [p for j in (2, 3, 4) for p in K.plates(leaves[j][1], (0.45,), (0.5, 1.5, 3.2))]
membranes += [K.web("Side0", "Side1", 4), K.web("Pipe0", "Pipe1", 2)]
prisms.append(K.sting(tail, -LONG - 30.6, 5.0))
SKIN = ["Side{k}", "Pipe{k}", "Lamp{k}", "Fin{k}"] + [f"Band{{k}}_{j}" for j in range(7)] + [f"Leaf{{k}}_{j}_{m}" for j in range(6) for m in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the tide goes, and it goes too.", grow=[("stream", "Stalk{k}_2", 0.97, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "a leaf with a point on it.", grow=[("blade", "Stalk{k}_3", 0.97, (1.0, 0.0, -0.3), 12.0)], thorns=["Stalk{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "nothing here but weed. Move along.", grow=[("prop", "Side{k}", 0.40, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "a scrap of the forest that let go.", grow=[("thread", "Stalk{k}_4", 0.97, (0.8, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "SeaDragon",
    "premise": "A thin pipe of a snout, a ringed body, and leaves growing off it everywhere until it might be weed.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.6,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leafy sea dragon (Phycodurus eques)", "kept": ["the pipe snout", "the ringed body", "three-lobed leaves on stalks", "small fins behind the neck"],
              "changed": ["no up: two faces the same", "a sting at the tail's tip"], "vessel": "no hull grows leaves"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "You drift more than you swim: steer early and let the water do it."},
}
