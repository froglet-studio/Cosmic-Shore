"""The Pug: two pugs, nose to nose.

THE REAL ANIMAL (Canis familiaris, the pug): it sat in the sleeves of Chinese emperors two thousand years ago, had its own guards, and has not forgotten. The forehead wrinkles were bred to look like the character for prince. One woke William of Orange when the assassins came, and has been carved on his tomb, at his feet. It snores.
THE HYPERSEA'S: N = 2. Two square little dogs facing, faces flat as plates touching at the heart, brows high and round, small folded ears hanging at the sides, a thick neck, a barrel on four short straight legs, and a tail curled up tight over the hip.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): snuffle. Snuffle. Fall asleep.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, 5.0), P(6.4, 12.6), P(13.0, 18.0), P(23.0, 19.0), P(31.0, 14.0), P(36.0, 4.0), P(44.0, -4.0), P(56.0, -6.0), P(68.0, -6.0), P(78.0, -8.0), P(84.0, -15.0), P(86.0, -24.0)], (2.4, 2.4), 4.8)          # a face flat as a plate, a high round brow, a thick neck, a short level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.4, -7.0), P(8.0, -13.0), P(16.0, -14.6), P(25.0, -14.0), P(30.0, -23.0), P(35.0, -36.0), P(45.0, -42.0), P(58.0, -39.0), P(71.0, -35.0), P(82.0, -34.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a short square jaw, a barrel of a chest
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.56, 0.66, 0.76, 0.95), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.14)[0]] + [P(11.0 - 2.2 * math.cos(q * 2 * math.pi / 6), 5.0 + 2.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.86)[0]] + [P(81.0 + (9.0 - 0.75 * q) * math.cos(-1.2 + q * 0.85), 4.0 + (9.0 - 0.75 * q) * math.sin(-1.2 + q * 0.85)) for q in range(9)], (3.8, 2.4), 3.6, normal=out))          # a tail curled up tight over the hip
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.265)[0], V(22.0, 8.0 * up, 14.0), V(18.0, 11.0 * up, 8.0), V(17.0, 11.4 * up, 1.0)], (2.4, 1.4), 3.6)          # a small folded ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.335)[0], V(29.0, 8.0 * up, 10.0), V(26.0, 11.0 * up, 5.0), V(18.0, 11.4 * up, 0.4)], (2.4, 1.4), 3.6)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.52)[0], V(44.0, 11.0 * up, -14.0), V(50.0, 15.0 * up, -24.0), V(61.0, 14.0 * up, -26.0), V(72.0, 12.0 * up, -24.0), V(80.0, 8.0 * up, -20.0), K.along(top, 0.94)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.55, 42.0), ("Stride", "ClawB", 0.83, 80.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (0.0 if w == "Prop" else 4.0), 8.0 * up, -51.0), V(r0 + (0.0 if w == "Prop" else 4.0) - s, 8.4 * up, -58.0), V(r0 - s, 8.6 * up, -66.0)], (5.0, 3.2), 4.6, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.0 * up, -68.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it will follow you anywhere.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "it woke the prince in time.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a great deal in a small space.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it snores.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Pug",
    "premise": "Two pugs, flat face to flat face.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pugs (Canis familiaris)", "kept": ["two square little dogs facing, faces flat as plates touching", "high round brows, small folded ears", "a barrel on four short straight legs, a tail curled tight over the hip"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 19.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Snuffle. Snuffle. Fall asleep."},
}
