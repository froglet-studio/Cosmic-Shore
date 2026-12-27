"""The Connochaetes: two wildebeest, brow to brow.

THE REAL ANIMAL (Connochaetes taurinus, the blue wildebeest): the spare parts of an ox, a horse and a goat, walking eight hundred kilometres a year in a circle after the rain. A calf stands within minutes and runs with the herd the same day. Bulls settle things on their knees, forehead to forehead, and say gnu. More than a million of them cross the Mara river, and what drowns there feeds it.
THE HYPERSEA'S: N = 2. Two high-shouldered animals facing, brows pressed together at the heart, long solemn faces hanging straight down, horns that go out and curl up like brackets, a beard under each throat, a back that slopes away from a hump, thin legs, and a horse's tail.

PRISMS: 4 down the slope of the back of each (8) + 1 under the belly of each (2) + 1 sting = 11.
MOTION (science): nod. Nod. Eight hundred kilometres.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 4.0), P(13.0, 5.0), P(21.0, 8.0), P(31.0, 12.0), P(40.0, 10.0), P(50.0, 2.0), P(62.0, -5.0), P(74.0, -9.0), P(84.0, -14.0), P(89.0, -25.0)], (2.6, 2.4), 4.8)          # a brow, a maned neck, a hump, a back that slopes away
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, -4.0), P(17.0, -8.0), P(24.0, -16.0), P(32.0, -27.0), P(44.0, -33.0), P(58.0, -32.0), P(72.0, -29.0), P(82.0, -30.0), K.along(top, 0.985)[0]], (2.6, 2.4), 4.8)          # a throat, a chest, a belly
    brow = rib(f"Mask{k}", f"Fore{k}", [K.along(top, 0.02)[0], P(4.0, -12.0), P(4.6, -26.0), P(5.0, -37.0), P(8.0, -42.0), P(13.0, -41.0)], (2.4, 2.0), 4.4)          # a long face hanging, a wide nose
    jaw = rib(f"Hood{k}", f"Fore{k}", [K.along(top, 0.13)[0], P(14.6, -8.0), P(14.0, -20.0), P(12.4, -31.0), P(13.6, -39.0)], (2.4, 2.0), 4.4)
    limbs += [brow, jaw]
    membranes.append(K.web(brow, jaw, 2))
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.66, 0.74, 0.82, 0.90), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.64,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Mask{k}", [K.along(brow, 0.17)[0]] + [P(8.0 - 1.5 * math.cos(q * 2 * math.pi / 6), -9.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.93)[0], P(95.0, -28.0), P(97.0, -44.0), P(95.0, -64.0)], (2.6, 4.6), 5.0, sway=WAG))          # a horse tail
    for q, (t, r, z) in enumerate(((0.17, 20.0, -31.0), (0.23, 24.0, -39.0), (0.29, 29.0, -46.0))):
        limbs.append(rib(f"Fringe{k}_{q}", f"Hind{k}", [K.along(low, t)[0], P(r, z + 9.0), P(r + 1.0, z)], (2.2, 0.8), 4.4, normal=out))          # a beard
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.07)[0], V(7.0, 8.0 * up, 5.0), V(8.0, 16.0 * up, 5.0), V(9.0, 21.0 * up, 11.0), V(9.0, 18.0 * up, 19.0), V(9.0, 13.0 * up, 22.0)], (4.0, 1.0), 4.0)          # a horn: out, and up like a bracket
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.17)[0], V(17.0, 7.0 * up, 2.0), V(22.0, 13.0 * up, -2.0)], (3.6, 0.9), 4.0)          # an ear
        limbs += [ear, edge]
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(42.0, 8.0 * up, -8.0), V(50.0, 11.0 * up, -18.0), V(62.0, 11.0 * up, -20.0), V(74.0, 9.0 * up, -20.0), V(82.0, 6.0 * up, -20.0), K.along(top, 0.95)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.45, 42.0), ("Stride", "ClawB", 0.83, 81.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (0.0 if w == "Prop" else 2.0), 6.0 * up, -48.0), V(r0 + (0.0 if w == "Prop" else 7.0) - s * 0.5, 6.4 * up, -60.0), V(r0 + (0.0 if w == "Prop" else 4.0) - s, 6.8 * up, -86.0)], (5.0, 1.6), 5.4, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 3.0 - s, 7.4 * up, -91.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"Fringe{{k}}_{q}" for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "follow the rain.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "on their knees.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a very long face.", grow=[("prop", "Hind{k}", 0.14, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "gnu, it says.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Connochaetes",
    "premise": "Two wildebeest, brow to brow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 23.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Blue wildebeest (Connochaetes taurinus)", "kept": ["two high-shouldered animals facing, long faces hanging straight down", "horns out and up like brackets, a beard under the throat", "a back sloping away from a hump, thin legs, a horse's tail"],
              "changed": ["the heart is between their brows", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Nod. Nod. Eight hundred kilometres."},
}
