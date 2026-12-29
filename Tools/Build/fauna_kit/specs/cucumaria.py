"""The Cucumaria: a sea apple, which has ten trees for a mouth and licks them one at a time.

THE REAL ANIMAL (Pseudocolochirus violaceus): a sea cucumber dressed for a party. It holds a crown of ten branching feelers up in the current, and every so often bends one in, sucks it clean and holds it up again. Five double rows of tube feet run down its sides. If it is frightened it swells to twice its size, and if that does not help it throws out its insides and leaves.
THE HYPERSEA'S: N = 2, and round: the same in both planes. A plump barrel, four double rows of tube feet standing off it, and a crown of eight little trees in front.

PRISMS: 2 on each of the four rows (8) + 1 at the back of two of them (2) + 1 sting = 11.
MOTION (science): one tree bends in. It comes out clean. The next.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 134.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

LICK = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.2}
FEET = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.4, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    for h, turn in (("A", 0.0), ("B", math.pi / 2)):          # two planes, the same in each: a round animal
        P = lambda r, z, a=a + turn: K.polar(r, a, z - S)
        row = rib(f"Row{h}{k}", None, [P(1.8, 24.4), P(9.0, 23.0), P(19.0, 12.0), P(24.0, -6.0), P(24.0, -26.0), P(18.0, -48.0), P(8.0, -62.0), P(2.0, -66.0)], (2.8, 1.8), 6.0)
        limbs.append(row)
        prisms += K.plates(row, (0.36, 0.56) if h == "B" else (0.36, 0.56, 0.76), (0.5, 2.1, 5.0))
        for j in range(5 if h == "A" else 4):          # tube feet, each with a sucker
            t = 0.24 + 0.14 * j
            q, e = K.along(row, t)[0], K.along(row, t + 0.03)[0]
            r0, z0, dr, dz = K.rz(q)[0], q[2] + S, K.rz(e)[0] - K.rz(q)[0], e[2] - q[2]
            n = math.hypot(dr, dz)
            limbs.append(rib(f"Tube{h}{k}_{j}", f"Row{h}{k}", [q, P(r0 - 7.0 * dz / n, z0 + 7.0 * dr / n)], (1.0, 1.7), 8.0, sway=dict(FEET, phase=0.8 * j)))
        for i, (b, L) in enumerate(((0.22, 36.0), (0.92, 34.0))):          # a little tree
            u, v = math.sin(b), math.cos(b)
            m, x, y = P(3.0 + 3.0 * i, 25.6 - 1.2 * i), 3.0 + 3.0 * i, 25.6 - 1.2 * i
            tree = rib(f"Tree{h}{k}_{i}", f"Row{h}{k}", [m, P(x + 0.5 * L * u, y + 0.5 * L * v), P(x + L * u, y + L * v)], (2.2, 0.7), 6.0, sway=dict(LICK, phase=1.6 * i + (0.8 if h == "B" else 0.0)))
            limbs.append(tree)
            for j in range(4 - i):          # its branches, longest in the middle
                t, w = 0.40 + 0.18 * j, (1.0 if j % 2 else -1.0)
                q = K.along(tree, t)[0]
                r0, z0 = K.rz(q)[0], q[2] + S
                l = (10.0, 12.0, 10.0, 7.0)[j]
                c, d = math.sin(b + 0.6 * w), math.cos(b + 0.6 * w)
                limbs.append(rib(f"Twig{h}{k}_{i}_{j}", f"Tree{h}{k}_{i}", [q, P(max(0.4, r0 + l * c), z0 + l * d)], (1.2, 0.8), 12.0, sway=dict(LICK, phase=1.6 * i + (0.8 if h == "B" else 0.0))))
membranes += [K.web("RowA0", "RowB0", 2), K.web("RowB0", "RowA1", 2), K.web("RowA1", "RowB1", 2), K.web("RowB1", "RowA0", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = [f"Tube{h}{{k}}_{j}" for h in "AB" for j in range(5 if h == "A" else 4)] + [f"Twig{h}{{k}}_{i}_{j}" for h in "AB" for i in range(2) for j in range(4 - i)]
FORMS = {
    "Time": K.form(limbs, N, "one tree goes in and comes out clean.", grow=[("stream", "TreeA{k}_0", 0.95, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it is poisonous, and has dressed to say so.", grow=[("blade", "TreeA{k}_1", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["TreeB{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "it swells to twice its size. That is the warning.", grow=[("prop", "RowA{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it leaves its insides behind and goes.", grow=[("thread", "TreeB{k}_0", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Cucumaria",
    "premise": "It has ten trees for a mouth and licks them one at a time.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 39.4,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea apple (Pseudocolochirus violaceus)", "kept": ["a crown of little branching trees", "rows of tube feet with suckers", "a plump barrel of a body"],
              "changed": ["it has come off its rock, and swims trees first", "a sting behind the barrel"], "vessel": "no hull licks its own branches"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "In. Clean. The next one."},
}
