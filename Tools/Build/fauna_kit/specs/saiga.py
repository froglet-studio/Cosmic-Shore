"""The Saiga: two antelopes from the middle of nowhere, with noses.

THE REAL ANIMAL (Saiga tatarica, the saiga of the Kazakh steppe): the nose hangs down over the mouth like a short trunk, and it is an air conditioner: it filters the dust in summer and warms the air in winter. They run in their hundreds of thousands. In three weeks of 2015 more than half of all the saiga in the world died, of a germ that had always lived in their noses and that a warm wet spring had woken up. A few years later there were over a million again. They nearly always have twins.
THE HYPERSEA'S: N = 2. Two light antelopes facing, swollen drooping noses touching, two ringed horns standing up like a lyre on each head, a thick ruff at the throat, thin legs, and a short tail.

PRISMS: 4 along the underside of each (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): stand. Sneeze. Gone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 4.6), P(11.0, 5.4), P(17.0, 3.0), P(24.0, 7.0), P(31.0, 3.0), P(36.0, -8.0), P(48.0, -13.0), P(64.0, -13.0), P(80.0, -12.0), P(89.0, -23.0)], (2.6, 2.0), 4.4)          # a swollen nose, a dip, a brow, a level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, -9.0), P(9.0, -12.0), P(15.0, -7.0), P(21.0, -8.0), P(25.0, -18.0), P(32.0, -31.0), P(48.0, -35.0), P(64.0, -33.0), P(78.0, -29.0), K.along(top, 0.985)[0]], (2.6, 2.0), 4.4)          # the nose hanging over the mouth, a ruff, a chest
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.38, 0.50, 0.62, 0.74), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.20)[0]] + [P(20.0 - 1.9 * math.cos(q * 2 * math.pi / 6), 0.0 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Barb{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(95.0, -20.0), P(98.0, -28.0)], (2.0, 1.6), 4.0))
    limbs.append(rib(f"Fringe{k}", f"Hind{k}", [K.along(low, 0.22)[0], P(20.0, -24.0), P(27.0, -36.0), K.along(low, 0.40)[0]], (2.0, 2.0), 5.0, normal=out))          # a ruff at the throat
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.225)[0], V(25.0, 4.0 * up, 14.0), V(31.0, 7.0 * up, 21.0), V(33.0, 6.0 * up, 28.0)], (3.4, 1.0), 3.0))          # a ringed horn
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.27)[0], V(33.0, 8.0 * up, 5.0), V(39.0, 10.0 * up, 3.0)], (2.8, 0.8), 3.6))          # an ear
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.36)[0], V(44.0, 9.0 * up, -20.0), V(62.0, 11.0 * up, -23.0), V(78.0, 8.0 * up, -20.0), K.along(top, 0.96)[0]], (1.8, 1.8), 7.0))
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.47)[0], V(41.0, 6.0 * up, -52.0), V(40.0 - 4.0 * up, 6.0 * up, -76.0)], (3.0, 2.2), 5.0, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.96)[0], V(78.0, 6.0 * up, -42.0), V(87.0 + 3.0 * up, 6.0 * up, -55.0), V(83.0 + 3.0 * up, 6.0 * up, -76.0)], (3.4, 2.2), 5.0, sway=WALK)
        limbs += [fore, hind]
        for w, leg in (("Claw", fore), ("ClawB", hind)):          # a hoof
            e = K.along(leg, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, [e[0] - 5.0 * math.cos(a), e[1] - 5.0 * math.sin(a), e[2] - 3.0]], (2.6, 1.8), 4.0, normal=out))
        if i == 0:
            prisms += K.plates(fore, (0.50,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (3.8, 2.5))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Barb{k}", "Fringe{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a hundred thousand of them, running.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "horns down.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Horn{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "nearly always twins.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "breathe in the cold, breathe out the warm.", grow=[("thread", "Prop{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Saiga",
    "premise": "Two antelopes from the middle of nowhere, with noses.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Saiga antelopes (Saiga tatarica)", "kept": ["two light antelopes facing, swollen drooping noses touching", "two ringed horns like a lyre on each head", "a ruff at the throat and thin legs"],
              "changed": ["the heart is where the noses touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Stand. Sneeze. Gone."},
}
