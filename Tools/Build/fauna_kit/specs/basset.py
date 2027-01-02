"""The Basset: two basset hounds, nose to nose.

THE REAL ANIMAL (Canis familiaris, the basset hound): only the bloodhound has a better nose, and the bloodhound has longer legs to be tired on. The ears drag on the ground and are said to stir up the scent. It is a big dog, thirty kilograms of it, on legs that were left out. It cannot be hurried, and it sings.
THE HYPERSEA'S: N = 2. Two long low dogs facing, long square muzzles touching at the heart, a domed skull, ears hanging right down to the ground, a loose throat, a very long back, four crooked little legs with big feet, and a tail carried up like a sabre.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): trudge. Trudge. Smell that again.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 2.6), P(14.0, 3.6), P(21.0, 5.6), P(26.0, 11.0), P(34.0, 12.0), P(40.0, 6.0), P(44.0, -5.0), P(50.0, -12.0), P(62.0, -14.0), P(78.0, -13.0), P(94.0, -13.0), P(104.0, -17.0), P(109.0, -28.0)], (2.4, 2.4), 5.0)          # a long square muzzle, a dome of a skull, a very long back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.4, -8.0), P(9.0, -11.4), P(20.0, -10.6), P(29.0, -14.0), P(35.0, -26.0), P(41.0, -40.0), P(51.0, -46.0), P(66.0, -43.0), P(82.0, -39.0), P(97.0, -37.0), K.along(top, 0.985)[0]], (2.4, 2.4), 5.0)          # a hanging lip, a loose throat, a chest near the ground
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.62, 0.72, 0.82), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(24.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 3.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.90)[0], P(111.0, -12.0), P(117.0, 0.0), P(118.0, 13.0), P(114.0, 23.0)], (3.0, 0.8), 4.4, sway=WAG))          # a sabre of a tail
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.235)[0], V(25.0, 8.0 * up, 0.0), V(23.0, 11.0 * up, -18.0), V(21.0, 11.0 * up, -38.0), V(23.0, 9.0 * up, -56.0)], (2.4, 1.4), 4.6)          # an ear, all the way down
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.33)[0], V(36.0, 9.0 * up, -2.0), V(36.0, 13.0 * up, -20.0), V(34.0, 13.0 * up, -40.0), V(27.0, 9.6 * up, -57.0)], (2.4, 1.4), 4.6)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.52)[0], V(50.0, 10.0 * up, -22.0), V(58.0, 14.0 * up, -31.0), V(76.0, 12.0 * up, -30.0), V(94.0, 11.0 * up, -28.0), V(102.0, 6.0 * up, -26.0), K.along(top, 0.96)[0]], (2.0, 2.0), 7.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 52.0), ("Stride", "ClawB", 0.87, 99.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0, 11.0 * up, -51.0), V(r0 - s, 8.6 * up, -59.0)], (5.0, 3.8), 4.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 10.0 * up, -61.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "left out: legs.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "it cannot be hurried.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "thirty kilograms of it.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "smell that again.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Basset",
    "premise": "Two basset hounds, nose to nose, ears to the ground.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Basset hounds (Canis familiaris)", "kept": ["two long low dogs facing, long square muzzles touching", "ears hanging right down to the ground from a domed skull", "a very long back on four crooked little legs, a tail up like a sabre"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Trudge. Trudge. Smell that again."},
}
