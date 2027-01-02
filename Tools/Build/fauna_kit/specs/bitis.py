"""The Bitis: two Gaboon vipers, tail to tail.

THE REAL ANIMAL (Bitis gabonica): the heaviest viper there is, as thick as a man's leg, with a carpet on its back. In a shop window the pattern would be too much. On the floor of a forest in the Congo it is a heap of dead leaves, and people step over it all their lives. It has the longest fangs of any snake, five centimetres, folded up like a pocket knife. It is so placid that hardly anybody has been bitten, and those mostly by treading on it, for which it can hardly be blamed.

THE HYPERSEA'S: N = 2. Two very fat short snakes seen from above lying in a curve, tails to the heart, facing out: a row of solid diamonds down the back, a thin tail, a thin neck, a huge flat leaf-shaped head with a stripe down it, and two little horns on the nose.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): be leaves.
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
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -20.0, 22.0, 12.0, droop=0.0, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line it lies along
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 3.0), P(12.0, c + 3.6), P(20.0, c + 2.0), P(28.0, c + 2.2), P(36.0, c + 3.0), P(44.0, c + 4.8), P(52.0, c + 7.5), P(60.0, c + 10.3), P(68.0, c + 12.7), P(76.0, c + 14.0), P(82.0, c + 12.8), P(87.0, c + 13.1), P(91.0, c + 18.7), P(95.0, c + 24.0), P(100.0, c + 23.8), P(107.0, c + 18.8), P(114.0, c + 12.1), P(118.0, c + 3.4)], (2.6, 1.8), 6.0)          # one edge: a thin tail, a very fat body, a thin neck, a head as broad as a hand
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c + -3.0), P(12.0, c + -6.4), P(20.0, c + -14.0), P(28.0, c + -18.6), P(36.0, c + -21.0), P(44.0, c + -21.2), P(52.0, c + -19.3), P(60.0, c + -15.7), P(68.0, c + -10.5), P(76.0, c + -4.8), P(82.0, c + 0.8), P(87.0, c + 3.1), P(91.0, c + -1.3), P(95.0, c + -6.0), P(100.0, c + -6.2), P(107.0, c + -4.0), P(114.0, c + -1.9), K.along(top, 0.985)[0]], (2.6, 1.8), 6.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    crest = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.03)[0], P(8.0, c + -0.2), P(16.0, c + -3.4), P(24.0, c + -7.3), P(32.0, c + -8.8), P(40.0, c + -8.8), P(48.0, c + -7.2), P(56.0, c + -4.4), P(64.0, c + -0.8), P(72.0, c + 2.9), P(80.0, c + 6.2), P(87.0, c + 8.1)], (1.4, 1.4), 8.0, normal=out)          # the line of the spine
    limbs.append(crest)
    for q, (r0, r1, z, w) in enumerate(((17.0, 29.0, -7.0, 5.6), (33.0, 46.0, -8.8, 8.0), (50.0, 63.0, -4.2, 8.4), (67.0, 79.0, 3.4, 6.6))):          # a carpet: solid diamonds down the back
        on = lambda r: min((K.along(crest, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Bar{k}_{q}", f"Crest{k}", [on(r0), P(r0 + 3.0, c + z + w), P(r1 - 3.0, c + z + w), on(r1)], (1.3, 1.3), 6.0, normal=out)
        y = rib(f"BarIn{k}_{q}", f"Crest{k}", [on(r0), P(r0 + 3.0, c + z - w), P(r1 - 3.0, c + z - w), on(r1)], (1.3, 1.3), 6.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.985)[0], P(121.0, c + 3.4 + s * 3.0), P(125.0, c + 3.4 + s * 3.6)], (1.6, 0.6), 4.0, normal=out))          # a little horn on the nose
        x = rib(f"Lamp{k}_{i}", f"{name}{k}", [near(side, r) for r in (92.0, 97.0, 104.0, 112.0)], (1.3, 1.3), 6.0, normal=out)          # a solid head with a pale stripe down the middle
        y = rib(f"LampIn{k}_{i}", f"{name}{k}", [near(side, 88.0), P(97.0, c + 9.0 + s * 2.4), P(105.0, c + 7.9 + s * 2.0), P(113.0, c + 5.5 + s * 1.8)], (1.3, 1.3), 6.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Crest{k}"] + [f"{w}{{k}}_{i}" for w in ("Lamp", "LampIn") for i in range(2)] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "be leaves.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 4.0)]),
    "Charge": K.form(limbs, N, "folded like a pocket knife.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "people step over it.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "placid.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Bitis",
    "premise": "Two Gaboon vipers, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gaboon vipers (Bitis gabonica)", "kept": ["two very fat short snakes from above, tails to the heart, facing out", "a row of solid diamonds down the back", "a thin neck, a huge flat leaf-shaped head, two little horns on the nose"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Be leaves."},
}
