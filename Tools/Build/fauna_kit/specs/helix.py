"""The Helix: two snails, horns touching, taking all evening about it.

THE REAL ANIMAL (Helix pomatia, the Roman snail): each of them is both he and she. When two meet that like the look of each other they rise up sole to sole and stroke one another with their horns, slowly, for hours. Then one of them fires a small sharp dart of chalk into the other. Nobody was sure for a long time why. The best answer is that it is a way of making an impression. Every one of them carries its house, and the door seals with chalk in the winter.
THE HYPERSEA'S: N = 2. Two snails face to face, four soft horns on each head reaching up and touching, a great coiled shell riding on each back, and a long flat foot tapering out behind.

PRISMS: 2 round each shell (4) + 3 along each foot (6) + 1 sting = 11.
MOTION (science): a slow wave runs along each foot. The horns feel about.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

CREEP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 1.2, "pow": 1.0}
FEEL = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    brow = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 2.6), P(14.0, 3.0), P(24.0, -6.0), P(36.0, -14.0), P(54.0, -18.0), P(72.0, -22.0), P(88.0, -27.0), P(100.0, -31.0)], (2.8, 2.0), 4.4, sway=CREEP)          # a blunt face, a neck, the top of the foot
    sole = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.4, -9.0), P(8.0, -20.0), P(16.0, -30.0), P(32.0, -34.0), P(56.0, -34.0), P(80.0, -34.0), K.along(brow, 0.985)[0]], (2.8, 2.0), 4.4, sway=CREEP)          # the sole of the foot
    limbs += [brow, sole]
    membranes.append(K.web(brow, sole, 2))
    prisms += K.plates(sole, (0.45, 0.62, 0.79), (0.5, 1.9, 4.6))
    cx, cz = 54.0, 2.0          # a great coiled shell
    turn = lambda q: P(cx + (25.0 * (1.0 - q / 25.0) ** 0.9 + 1.0) * math.cos(math.radians(218.0 - 40.0 * q)), cz + (25.0 * (1.0 - q / 25.0) ** 0.9 + 1.0) * math.sin(math.radians(218.0 - 40.0 * q)))
    shell = rib(f"Dome{k}", f"Fore{k}", [K.along(brow, 0.30)[0]] + [turn(q) for q in range(10)], (3.6, 2.4), 5.4)
    limbs.append(shell)
    whorl = rib(f"Wake{k}", f"Dome{k}", [K.along(shell, 0.985)[0]] + [turn(q) for q in range(10, 19)], (2.4, 1.8), 4.6)
    core_ = rib(f"Knob{k}", f"Wake{k}", [K.along(whorl, 0.985)[0]] + [turn(q) for q in range(19, 24)], (1.8, 1.4), 2.8)
    limbs += [whorl, core_]
    membranes.append(K.web(shell, whorl, 2))
    prisms += K.plates(shell, (0.77, 0.86), (0.5, 1.9, 4.6))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Case{k}_{i}", f"Dome{k}", [K.along(shell, 0.16)[0], V(40.0, 11.0 * up, 1.0), V(54.0, 15.0 * up, 2.0), V(68.0, 11.0 * up, 1.0), K.along(shell, 0.55)[0]], (1.8, 1.8), 6.0))          # the shell is round, both sides
        horn = rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(brow, 0.10)[0], V(12.0, 3.0 * up, 12.0), V(12.0, 6.0 * up, 23.0)], (2.6, 1.2), 5.6, sway=FEEL)          # a tall horn with an eye on it
        limbs.append(horn)
        e = V(12.0, 6.0 * up, 23.0)
        ball = lambda q: [e[0] + 2.7 * math.sin(q * math.pi / 4) * math.cos(a), e[1] + 2.7 * math.sin(q * math.pi / 4) * math.sin(a), e[2] + 2.7 - 2.7 * math.cos(q * math.pi / 4)]
        limbs.append(rib(f"Lamp{k}_{i}", f"Horn{k}_{i}", [K.along(horn, 0.985)[0]] + [ball(q) for q in range(1, 9)], (1.4, 1.4), 2.0, normal=out, sway=FEEL))
        limbs.append(rib(f"Barb{k}_{i}", f"Hind{k}", [K.along(sole, 0.03)[0], V(3.0, 5.0 * up, -10.0)], (2.0, 1.4), 4.0, sway=FEEL))          # and a short one
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Knob{k}"] + [f"{w}{{k}}_{i}" for w in ("Case", "Horn", "Lamp", "Barb") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "all evening about it.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a small sharp dart, to make an impression.", grow=[("blade", "Fore{k}", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Dome{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "go in, and shut the door.", grow=[("prop", "Dome{k}", 0.3, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "feel about with all four horns.", grow=[("thread", "Hind{k}", 0.8, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Helix",
    "premise": "Two snails, horns touching, taking all evening about it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Roman snails, courting (Helix pomatia)", "kept": ["two snails face to face", "tall horns with an eye on each", "a great coiled shell on each back", "a long flat foot"],
              "changed": ["the heart is where the faces touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "A slow wave runs along each foot. The horns feel about."},
}
