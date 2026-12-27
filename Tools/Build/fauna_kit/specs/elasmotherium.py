"""The Elasmotherium: two Siberian unicorns, horn beside horn.

THE REAL ANIMAL (Elasmotherium sibiricum): a rhinoceros the size of a mammoth that grazed the steppe from the Don to Kazakhstan, and was still there when people were: the last ones died about thirty-nine thousand years ago. Nobody has found the horn, only the great dome of bone on the brow that it stood on, a metre round, so everybody has drawn it for themselves. It had long legs for a rhinoceros and may have galloped. It ate dry grass, and its teeth never stopped growing.
THE HYPERSEA'S: N = 2. Two huge shaggy beasts facing, square lips touching at the heart, one enormous horn standing up from the middle of the brow of each, a great hump over the shoulders, hair hanging in a skirt from the belly, four pillars of legs, and a short tufted tail.

PRISMS: 4 along the back of each (8) + 1 on the horn's side of the belly of each (2) + 1 sting = 11.
MOTION (science): graze. Sway. Charge.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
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

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
SKIRT = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 0.0), P(18.0, -2.0), P(24.0, 1.0), P(30.0, -3.0), P(37.0, -5.0), P(45.0, 3.0), P(54.0, 5.0), P(64.0, -3.0), P(78.0, -10.0), P(92.0, -12.0), P(102.0, -20.0), P(106.0, -32.0)], (2.6, 2.6), 5.0)          # a long low face, a boss on the brow, a nape, a great hump, a sloping back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -10.0), P(16.0, -17.0), P(26.0, -20.0), P(34.0, -28.0), P(42.0, -42.0), P(50.0, -55.0), P(56.0, -52.0), P(62.0, -60.0), P(69.0, -54.0), P(75.0, -61.0), P(81.0, -54.0), P(88.0, -56.0), P(98.0, -46.0), K.along(top, 0.985)[0]], (2.6, 2.6), 5.0)          # a square lip, a jaw, a deep belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.64, 0.74, 0.84, 0.94), (0.5, 1.9, 4.6)) + K.plates(low, (0.52,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(20.0 - 1.5 * math.cos(q * 2 * math.pi / 6), -7.6 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    h1 = rib(f"Horn{k}", f"Fore{k}", [K.along(top, 0.115)[0], P(17.6, 9.0), P(21.0, 20.0), P(25.6, 31.0)], (3.0, 1.0), 4.4)          # one enormous horn, up from the brow
    h2 = rib(f"HornB{k}", f"Fore{k}", [K.along(top, 0.245)[0], P(29.6, 9.0), P(28.4, 20.0), P(26.4, 30.6)], (3.0, 1.0), 4.4)
    limbs += [h1, h2]
    membranes.append(K.web(h1, h2, 2))
    limbs.append(rib(f"Mask{k}", f"Fore{k}", [K.along(top, 0.28)[0], P(38.0, 2.0), P(42.0, 5.0)], (3.4, 1.2), 3.0))          # an ear
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(112.0, -34.0), P(114.0, -48.0), P(112.0, -58.0)], (2.4, 2.8), 5.0, sway=SKIRT))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(48.0, 15.0 * up, -22.0), V(68.0, 17.0 * up, -28.0), V(90.0, 14.0 * up, -28.0), K.along(top, 0.96)[0]], (2.2, 2.2), 7.0))
        s = 4.0 * up
        for w, c, t, r0, b in (("Prop", "Claw", 0.50, 48.0, 2.0), ("Stride", "ClawB", 0.88, 95.0, 4.0)):          # a pillar of a leg
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + b, 9.0 * up, -70.0), V(r0 - s, 9.0 * up, -92.0)], (6.4, 4.0), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(r0 - 7.0 - s, 9.0 * up, -95.0)], (4.0, 2.6), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "HornB{k}", "Mask{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it may have galloped.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "nobody has found the horn.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the size of a mammoth.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "everybody has drawn it for themselves.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Elasmotherium",
    "premise": "Two Siberian unicorns, lip to lip, one enormous horn on each brow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Elasmotherium (Elasmotherium sibiricum)", "kept": ["two huge shaggy beasts facing, square lips touching", "one enormous horn standing up from the middle of the brow", "a great hump over the shoulders, hair hanging in a skirt, pillars of legs"],
              "changed": ["the heart is between their lips", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.5, "speed_ease": 1.4, "feel": "Graze. Sway. Charge."},
}
