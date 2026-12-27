"""The Paramecium: a slipper of clear jelly fringed all round with beating hairs, a groove folded into its side and two stars pulsing inside.

THE REAL ANIMAL (Paramecium caudatum): it corkscrews forward on thousands of hairs, bumps, backs off, turns a little and tries again.
THE HYPERSEA'S: N = 2: turned half round its long line it is the same slipper.

PRISMS: 3 on the rim = 3 a side, + 1 sting = 7.
MOTION (science): the hairs beat in waves that run from front to back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


WAVE = {"dir": [0, 0, 1], "amp": 1.8, "waves": 2.2, "pow": 0.5}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.0, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 9.0]], girth=(0.5, 0.2), design="whip", step=1.8, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    s = 1 if k == 0 else -1
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = rib(f"Rim{k}", None, [P(0.3, -1.8), P(0.3, 8.0), P(4.6, 6.6), P(7.6, 2.0), P(8.6, -5.0), P(8.8, -13.0), P(10.2, -22.0), P(10.0, -31.0), P(7.0, -39.0), P(3.0, -LONG + 0.6), P(0.4, -LONG - 0.6)], (1.2, 1.0), 2.4)
    limbs.append(rim)
    inner = rib(f"Skin{k}", f"Rim{k}", [K.along(rim, 0.20)[0], P(5.8, 1.0), P(6.8, -5.6), P(7.0, -13.0), P(8.2, -22.0), P(8.0, -30.4), P(5.4, -37.4), P(1.0, -LONG + 2.0)], (0.7, 0.7), 3.0)
    limbs.append(inner)
    for j in range(16):          # the fringe, leaning back in a wave
        t = 0.20 + 0.775 * j / 15
        q, ax = K.along(rim, t); r, z = math.hypot(q[0], q[1]), q[2]
        lean = 0.8 + 0.7 * math.sin(1.05 * j)
        limbs.append(K.grown(f"Hair{k}_{j}", f"Rim{k}", [q, P(r + 2.2 * (1.0 if z < 4 else 0.7), z - 0.5 * lean + (1.6 if z > 4 else 0)), P(r + 3.6 * (1.0 if z < 4 else 0.7), z - 2.0 * lean + (2.6 if z > 4 else 0))], girth=(0.45, 0.08), design="spar", section=2, step=2.2, sway=dict(WAVE, phase=0.5 * j)))
    # the groove: a folded lip from the rim to the middle
    groove = rib(f"Groove{k}", f"Rim{k}", [K.along(rim, 0.36)[0], P(5.4, -6.6), P(2.6, -12.0), P(1.0, -17.6)], (1.6, 1.2), 1.8)
    limbs.append(groove)
    star = rib(f"Star{k}", "Core", [P(0.6, -30.6)] + [P(*q) for q in loop(4.0, -32.4, 1.5, 1.5, 9)], (1.2, 1.2), 1.0)
    limbs.append(star)
    for j in range(6):          # the pulsing star's rays
        b = j * 2 * math.pi / 6 + 0.3
        want = P(4.0 + 1.5 * math.cos(b), -32.4 + 1.5 * math.sin(b))
        t = min((s / 200 for s in range(201)), key=lambda s: math.dist(K.along(star, s)[0], want))
        limbs.append(K.grown(f"Ray{k}_{j}", f"Star{k}", [K.along(star, t)[0], P(4.0 + 3.3 * math.cos(b), -32.4 + 3.3 * math.sin(b))], girth=(0.6, 0.15), design="spar", section=2, step=1.6))
    bean = rib(f"Bean{k}", "Core", [P(0.5, -19.4), P(2.8, -20.0), P(3.6, -23.0), P(2.6, -26.0), P(0.5, -26.6)], (1.5, 1.3), 1.4)          # the kernel
    limbs.append(bean)
    limbs += [rib(f"Dot{k}_{j}", f"Skin{k}", [min((K.along(inner, u / 200)[0] for u in range(201)), key=lambda q: math.dist(q, P(r + 0.8, z)))] + [P(*q) for q in loop(r, z, 0.8, 0.8, 6)], (0.8, 0.8), 0.8) for j, (r, z) in enumerate(((5.4, -18.0), (6.0, -26.4)))]
    prisms += K.plates(rim, (0.44, 0.60, 0.76), (0.6, 1.7, 3.4))
membranes += [K.web("Rim0", "Skin0", 2), K.web("Rim1", "Skin1", 2), K.web("Bean0", "Bean1", 3)]
prisms.append(K.sting(tail, -LONG - 9.4, 4.0))
SKIN = ["Rim{k}", "Skin{k}", "Groove{k}", "Star{k}", "Bean{k}", "Dot{k}_0", "Dot{k}_1"] + [f"Ray{{k}}_{j}" for j in range(6)] + [f"Hair{{k}}_{j}" for j in range(16)]
FORMS = {
    "Time": K.form(limbs, N, "corkscrewing through a drop as if it were an ocean.", grow=[("stream", "Rim{k}", 0.90, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "every hair of it lets fly at once.", grow=[("blade", "Rim{k}", 0.60, (1.0, 0.0, -0.3), 7.0)], thorns=["Groove{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two of them, side by side, trading secrets.", grow=[("prop", "Rim{k}", 0.62, (1.0, 0.0, 0.0), 4.0)]),
    "Space": K.form(limbs, N, "a slipper, a long way down the tube.", grow=[("thread", "Rim{k}", 0.86, (1.0, 0.0, -0.8), 20.0)]),
}


SPEC = {
    "species": "Paramecium",
    "premise": "A slipper of clear jelly fringed all round with beating hairs, a groove folded into its side and two stars pulsing inside.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Paramecium caudatum", "kept": ["the slipper", "the fringe of hairs", "the groove", "the two pulsing stars"],
              "changed": ["no up: half a turn and it is the same", "a sting where it had a tuft"], "vessel": "no hull is a single cell"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "It corkscrews forward, bumps, backs away a little, turns, and tries again."},
}

K.solid(SPEC, hoops=2, line=False)          # drawn flat, then given its thickness
