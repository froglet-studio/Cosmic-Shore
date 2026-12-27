"""The Lepas: a goose barnacle, which is a shrimp standing on its head in a china box, kicking food into its mouth.

THE REAL ANIMAL (Lepas anatifera): it hangs in crowds from anything adrift. Five white plates edged in black make the box; a leathery stalk, longer than a hand, holds it on. The feathery net that sweeps out of the gap is its feet. People once saw the plates, the neck and the feathers and agreed that this was where geese came from.
THE HYPERSEA'S: N = 2. In one plane, two pointed valves standing open, each cut by the seams of its plates, with combed feet curling out of the gap, and a long wrinkled stalk behind that ends in a holdfast. In the other, how thin the box is.

PRISMS: 3 on the edge of each side of the box (6) + 2 down each side of the stalk (4) + 1 sting = 11.
MOTION (science): grab. Pull it in. Grab.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

GRAB = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.25, "pow": 1.2}
STEM = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.5, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: a thin box
    side = rib(f"Side{k}", None, [P(1.8, 24.4), P(6.0, 27.0), P(14.0, 40.0), P(20.0, 26.0), P(28.0, 6.0), P(27.0, -14.0), P(17.0, -32.0), P(5.0, -41.0)], (3.2, 2.2), 3.0)          # one valve, with a point
    limbs.append(side)
    prisms += K.plates(side, (0.42, 0.58, 0.74), (0.5, 2.1, 5.2))
    # the seams between the plates: one down the middle of each half, two across
    keel = rib(f"Keel{k}", f"Side{k}", [K.along(side, 0.05)[0], P(4.6, 12.0), P(5.4, -8.0), P(4.6, -26.0), K.along(side, 0.985)[0]], (2.4, 1.8), 3.4)
    limbs.append(keel)
    for j, (t, u) in enumerate(((0.36, 0.16), (0.66, 0.56))):          # the seams between the plates
        limbs.append(rib(f"Seam{k}_{j}", f"Side{k}", [K.along(side, t)[0], K.along(keel, u)[0]], (3.0, 2.4), 3.0))
    stem = rib(f"Stem{k}", f"Side{k}", [K.along(side, 0.985)[0], P(4.4, -50.0), P(5.6, -58.0), P(4.4, -66.0), P(5.6, -74.0), P(4.4, -82.0), P(5.6, -90.0), P(4.4, -98.0), P(6.0, -110.0), P(12.0, -118.0)], (2.4, 1.6), 3.4, sway=STEM)
    limbs.append(stem)
    prisms += K.plates(stem, (0.34, 0.66), (0.5, 1.7, 4.0))
    limbs.append(rib(f"Hold{k}", f"Stem{k}", [K.along(stem, 0.88)[0], P(10.0, -124.0), P(10.0, -132.0)], (1.8, 0.6), 4.0))
    for i, pts in enumerate((((2.0, 42.0), (4.0, 57.0), (10.0, 66.0), (16.0, 63.0)), ((4.0, 42.0), (11.0, 55.0), (21.0, 60.0), (26.0, 54.0)), ((7.0, 40.0), (19.0, 48.0), (30.0, 49.0), (33.0, 41.0)))):          # its feet: combs that curl over
        foot = rib(f"Cirrus{k}_{i}", f"Side{k}", [P(2.4 + 0.8 * i, 25.0)] + [P(*q) for q in pts], (2.0, 0.6), 3.0, sway=dict(GRAB, phase=0.7 * i))
        limbs.append(foot)
        for j in range(6):          # the bristles, all on the inside of the curl
            t = 0.32 + 0.12 * j
            q, e = K.along(foot, t)[0], K.along(foot, t + 0.04)[0]
            r0, z0, dr, dz = K.rz(q)[0], q[2] + S, K.rz(e)[0] - K.rz(q)[0], e[2] - q[2]
            n = math.hypot(dr, dz)
            limbs.append(rib(f"Hair{k}_{i}_{j}", f"Cirrus{k}_{i}", [q, P(r0 + 8.0 * dz / n, z0 - 8.0 * dr / n)], (0.8, 0.3), 5.0, sway=dict(GRAB, phase=0.7 * i)))
    limbs.append(rib(f"Case{k}", None, [Q(1.8, 24.4), Q(6.4, 14.0), Q(8.4, -4.0), Q(6.4, -24.0), Q(3.4, -41.0)], (1.8, 1.3), 5.0))
membranes += [K.web("Side0", "Keel0", 2), K.web("Side1", "Keel1", 2), K.web("Stem0", "Stem1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Case{k}", "Hold{k}", "Seam{k}_0", "Seam{k}_1", "Cirrus{k}_0", "Cirrus{k}_1", "Cirrus{k}_2"] + [f"Hair{{k}}_{i}_{j}" for i in range(3) for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "it is standing on its head, and it is not embarrassed.", grow=[("stream", "Cirrus{k}_2", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the box shuts.", grow=[("blade", "Cirrus{k}_2", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Cirrus{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "five plates, and somebody inside.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "anything adrift will do.", grow=[("thread", "Cirrus{k}_2", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Lepas",
    "premise": "A shrimp standing on its head in a china box, kicking food into its mouth.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 42.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Goose barnacle (Lepas anatifera)", "kept": ["a pointed box of plates with seams", "a net of curled feathery feet", "a long wrinkled stalk and a holdfast"],
              "changed": ["it has let go, and swims box first", "a sting behind the stalk"], "vessel": "no hull stands on its head"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Grab. Pull it in. Grab."},
}
