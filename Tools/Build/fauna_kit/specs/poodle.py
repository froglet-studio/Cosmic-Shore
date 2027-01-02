"""The Poodle: two show poodles, nose to nose.

THE REAL ANIMAL (Canis familiaris, the standard poodle): a water dog. Its name is from the German for a puddle, and the haircut began as work clothes: shaved behind so that it could swim, with the wool left on over the chest and in a bracelet round each joint to keep out the cold of a marsh in winter, and a ribbon on the head so that the hunter could see which dog was whose. It is held to be the second cleverest of all the dogs, and may well be behind the haircut.
THE HYPERSEA'S: N = 2. Two proud dogs facing, long fine noses touching at the heart, a great puff of hair on the head and a greater one round the chest, a bare slim waist, long bare legs each with a ball of wool above the foot, and a bare tail held straight up with a ball at the tip.

PRISMS: 4 round the mane of each (8) + 1 on the rump of each (2) + 1 sting = 11.
MOTION (science): prance. Prance. Turn.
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

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    def ball(r, z, g, n, up=0.0):
        return [V(r - g * math.cos(q * 2 * math.pi / n), up, z + g * math.sin(q * 2 * math.pi / n)) for q in range(n + 1)]
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 2.0), P(20.0, 4.0), P(24.0, 9.0), P(23.0, 18.0), P(30.0, 25.0), P(39.0, 23.0), P(43.0, 13.0), P(45.0, 5.0), P(54.0, 6.0), P(62.0, -2.0), P(66.0, -14.0), P(76.0, -19.0), P(86.0, -17.0), P(93.0, -24.0)], (2.4, 2.4), 4.4)          # a fine long nose, a puff of a topknot, a mane, a bare waist
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -3.2), P(20.0, -4.4), P(29.0, -5.0), P(29.0, -13.0), P(27.0, -26.0), P(34.0, -39.0), P(47.0, -43.0), P(59.0, -37.0), P(66.0, -31.0), P(78.0, -31.0), P(88.0, -34.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.4)          # a jaw, a great round ruff of a chest, a tuck
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.42, 0.51, 0.60), (0.5, 1.9, 4.6)) + K.plates(top, (0.76, 0.94), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.16)[0]] + ball(23.0, 2.6, 1.5, 6), (2.2, 2.2), 2.4, normal=out))
    t = rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(95.0, -8.0), P(97.0, 6.0)], (2.6, 1.8), 5.0, sway=WAG)          # a bare tail straight up
    limbs.append(t)
    limbs.append(rib(f"Knob{k}", t["name"], [K.along(t, 0.985)[0]] + ball(97.4, 14.0, 7.6, 9), (3.6, 3.6), 4.6, normal=out))          # the ball at its tip
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.36)[0], V(34.0, 9.0 * up, 12.0), V(35.0, 11.0 * up, 0.0), V(34.0, 9.0 * up, -10.0), K.along(low, 0.27)[0]], (4.0, 3.0), 4.4)          # a long woolly ear
        limbs.append(ear)
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.57)[0], V(48.0, 15.0 * up, -8.0), V(44.0, 17.0 * up, -24.0), K.along(low, 0.55)[0]], (2.6, 2.6), 5.0))          # the ruff has breadth
        s = 5.0 * up
        for w, c, b, src, at, r0, bend in (("Prop", "Claw", "Band", low, 0.60, 46.0, 0.0), ("Stride", "ClawB", "Case", low, 0.92, 88.0, 7.0)):          # a long bare leg, a ball of wool, a small foot
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(src, at)[0], V(r0 + bend, 6.0 * up, -56.0), V(r0 - s, 6.0 * up, -84.0)], (3.0, 1.8), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{b}{k}_{i}", leg["name"], [K.along(leg, 0.72)[0]] + ball(r0 + bend * 0.4 - s * 0.6, -71.0, 7.0, 8, 6.0 * up), (3.2, 3.2), 5.0, normal=out))
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(r0 - 7.0 - s, 6.0 * up, -86.0)], (2.4, 1.6), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (3.8, 2.5))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}", "Knob{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Band", "Case", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "prance, prance, turn.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "the second cleverest dog.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "work clothes, for a marsh in winter.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a ribbon, to know it by.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Poodle",
    "premise": "Two show poodles, nose to nose.",
    "role": "predator",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Standard poodles (Canis familiaris)", "kept": ["two proud dogs facing, long fine noses touching", "a great puff of hair on the head and a greater one round the chest, a bare waist", "a ball of wool above each foot and at the tip of the upright tail"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Prance. Prance. Turn."},
}
