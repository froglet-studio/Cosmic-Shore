"""The Llama: two llamas, nose to nose.

THE REAL ANIMAL (Lama glama, the llama): a small camel with no hump, made out of the guanaco by people in the Andes some six thousand years ago to carry things. It will take a quarter of its own weight up a mountain all day; load it with more, and it sits down, and that is the end of the discussion. It hums, to its young and to itself. It spits, mostly at other llamas, about food. Farmers put one in with the sheep, and it adopts them, and sees off coyotes.
THE HYPERSEA'S: N = 2. Two woolly beasts facing, soft short noses touching at the heart, ears like two bananas standing up, a fringe between them, a tall straight woolly neck like a post, a level body shaggy along the under side, a tuft of a tail held up, and four neat legs.

PRISMS: 4 along the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): hum. Look down the nose. Sit.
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
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, 3.4), P(12.0, 6.0), P(18.0, 11.0), P(25.0, 12.0), P(30.0, 6.0), P(31.0, -6.0), P(33.0, -20.0), P(37.0, -33.0), P(45.0, -39.0), P(60.0, -39.0), P(76.0, -38.0), P(86.0, -43.0)], (2.4, 2.4), 4.4)          # a short soft nose, a fringed crown, a neck like a post, a level woolly back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -5.0), P(13.0, -5.4), P(18.0, -8.0), P(18.0, -20.0), P(20.0, -34.0), P(23.0, -48.0), P(32.0, -60.0), P(42.0, -61.0), P(50.0, -65.0), P(58.0, -61.0), P(66.0, -64.0), P(76.0, -58.0), P(84.0, -57.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.4)          # a throat, a chest, shaggy wool hanging under the belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.64, 0.76, 0.88), (0.5, 1.9, 4.6)) + K.plates(low, (0.36,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(17.4 - 1.7 * math.cos(q * 2 * math.pi / 6), 4.0 + 1.7 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Tuft{k}", f"Fore{k}", [K.along(top, 0.15)[0], P(17.0, 15.0), P(12.0, 14.0)], (3.6, 1.0), 3.4))          # a fringe
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(91.0, -36.0), P(96.0, -35.0), P(98.0, -43.0)], (3.6, 2.0), 4.0))          # a tuft of a tail, up and over
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.20)[0], V(22.0, 5.0 * up, 19.0), V(21.0, 5.4 * up, 26.0), V(17.0, 3.4 * up, 30.0), V(20.0, 2.6 * up, 22.0), K.along(top, 0.225)[0]], (2.6, 2.2), 3.4))          # an ear like a banana
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(38.0, 11.0 * up, -48.0), V(56.0, 13.0 * up, -51.0), V(76.0, 10.0 * up, -49.0), K.along(top, 0.97)[0]], (2.0, 2.0), 6.0))
        limbs.append(rib(f"Band{k}_{i}", f"Fore{k}", [K.along(top, 0.30)[0], V(26.0, 7.0 * up, -8.0), V(26.0, 8.0 * up, -26.0), K.along(top, 0.53)[0]], (2.0, 2.0), 6.0))          # the neck has breadth too
        s = 3.0 * up
        for w, c, t, r0, b in (("Prop", "Claw", 0.56, 36.0, 0.0), ("Stride", "ClawB", 0.90, 80.0, 6.0)):          # a neat straight leg
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + b, 6.0 * up, -80.0), V(r0 - s, 6.0 * up, -104.0)], (5.0, 2.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(r0 - 7.0 - s, 6.0 * up, -107.0)], (2.8, 1.8), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Tuft{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Band", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a quarter of its weight, and no more.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "mostly at other llamas.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "sits down, and that is that.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "six thousand years up the same path.", grow=[("thread", "Fore{k}", 0.4, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Llama",
    "premise": "Two llamas, nose to nose.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Llamas (Lama glama)", "kept": ["two woolly beasts facing, short soft noses touching", "ears like two bananas, a fringe between them", "a tall straight neck like a post, a shaggy body, a tuft of a tail"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hum. Look down the nose. Sit."},
}
