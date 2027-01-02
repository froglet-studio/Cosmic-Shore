"""The Crocuta: two spotted hyenas, nose to nose.

THE REAL ANIMAL (Crocuta crocuta): nearer to a cat than to a dog, and most like neither. It kills most of what it eats and gets the blame for stealing it from lions, who steal it from the hyena. It eats the bones, the horns and the teeth. The clan is ruled by its females, a cub inherits its mother's rank, and the laugh is what the one being chased away from the meal sounds like.
THE HYPERSEA'S: N = 2. Two high-shouldered beasts facing, blunt heavy muzzles touching at the heart, big round ears, a ragged mane standing down a thick neck, a back that falls away from tall shoulders to a low rump, long forelegs and short crouched hind ones, and a short brush of a tail.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): lope. Lope. Laugh.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 2.0), P(15.0, 4.0), P(21.0, 10.0), P(29.0, 12.0), P(35.0, 9.0), P(40.0, 14.0), P(43.0, 9.0), P(48.0, 14.0), P(51.0, 8.0), P(56.0, 11.0), P(60.0, 4.0), P(70.0, -5.0), P(81.0, -15.0), P(91.0, -25.0), P(97.0, -37.0)], (2.4, 2.2), 4.8)          # a blunt muzzle, a broad brow, a ragged mane, high shoulders, a falling back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -7.0), P(15.0, -9.0), P(26.0, -9.0), P(34.0, -15.0), P(41.0, -29.0), P(51.0, -36.0), P(64.0, -37.0), P(77.0, -41.0), P(88.0, -49.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a heavy jaw, a thick neck, a deep chest, a belly tucked up
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.71, 0.78, 0.85, 0.92), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.60,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(20.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 3.4 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(103.0, -38.0), P(106.0, -50.0), P(105.0, -64.0)], (3.0, 4.6), 5.0, sway=WAG))          # a short brush of a tail
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.185)[0], V(24.0, 6.0 * up, 17.0), V(28.0, 9.0 * up, 22.0), V(33.0, 9.0 * up, 21.0)], (2.4, 1.6), 3.6)          # a big round ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.265)[0], V(33.0, 6.0 * up, 14.0), V(35.0, 9.0 * up, 18.0), V(33.4, 9.0 * up, 20.6)], (2.4, 1.6), 3.6)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.56)[0], V(52.0, 9.0 * up, -8.0), V(56.0, 13.0 * up, -20.0), V(67.0, 13.0 * up, -26.0), V(80.0, 11.0 * up, -31.0), V(90.0, 7.0 * up, -34.0), K.along(top, 0.93)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 47.0), ("Stride", "ClawB", 0.80, 87.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (1.0 if w == "Prop" else 7.0), 7.0 * up, -58.0), V(r0 + (1.0 if w == "Prop" else 8.0) - s, 7.6 * up, -68.0), V(r0 - s, 8.0 * up, -82.0)], (5.0, 2.6), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.0 * up, -85.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it can lope all night.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "it eats the bones.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a neck that carries half a zebra.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the laugh.", grow=[("thread", "Fore{k}", 0.4, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Crocuta",
    "premise": "Two spotted hyenas, nose to nose, shoulders high.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spotted hyenas (Crocuta crocuta)", "kept": ["two high-shouldered beasts facing, blunt heavy muzzles touching", "big round ears and a ragged mane down a thick neck", "a back falling away to a low rump, long forelegs, a short brush of a tail"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Lope. Lope. Laugh."},
}
