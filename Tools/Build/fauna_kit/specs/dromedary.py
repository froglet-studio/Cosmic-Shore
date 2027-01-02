"""The Dromedary: two one-humped camels, lip to lip.

THE REAL ANIMAL (Camelus dromedarius): there are none left wild and there have not been for two thousand years; every one alive belongs to somebody, except in Australia, where they got away. The hump is fat, not water. It carries its fat in one place so that the rest of it can stay cool. It can lose a third of the water in its body and drink it back in ten minutes, and it shuts its nostrils when the wind gets up.
THE HYPERSEA'S: N = 2. Two tall rangy beasts facing, long soft lips touching at the heart, small heads held high on a neck that hangs in a deep curve like a rope, one steep hump in the middle of the back, very long thin legs with flat round feet, and a thin tail.

PRISMS: 4 over the hump and rump of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): pace. Pace. Groan.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 3.0), P(14.0, 4.0), P(21.0, 8.0), P(27.0, 6.0), P(30.0, -4.0), P(32.0, -18.0), P(37.0, -29.0), P(46.0, -32.0), P(54.0, -27.0), P(62.0, -12.0), P(70.0, -5.0), P(77.0, -11.0), P(85.0, -26.0), P(95.0, -31.0), P(103.0, -39.0), P(106.0, -50.0)], (2.4, 2.2), 5.2)          # soft lips, a small high head, a hanging neck, one steep hump, a sloping rump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.6, -6.6), P(14.0, -7.0), P(20.0, -9.0), P(21.0, -20.0), P(23.0, -34.0), P(29.0, -46.0), P(39.0, -56.0), P(51.0, -63.0), P(65.0, -62.0), P(80.0, -57.0), P(94.0, -56.0), K.along(top, 0.985)[0]], (2.4, 2.2), 5.2)          # a jaw, a deep curve of a neck, a chest, a belly tucked up
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.57, 0.68, 0.79, 0.90), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.60,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.09)[0]] + [P(19.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 1.4 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(111.0, -52.0), P(113.0, -64.0), P(112.0, -76.0)], (1.6, 2.6), 5.0, sway=WAG))          # a thin tail with a tuft
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.135)[0], V(25.6, 3.2 * up, 10.4), V(28.6, 3.8 * up, 9.0)], (1.8, 1.0), 2.8)          # a tiny ear
        limbs.append(ear)
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.44)[0], V(48.0, 9.0 * up, -40.0), V(56.0, 13.0 * up, -47.0), V(70.0, 14.0 * up, -48.0), V(84.0, 11.0 * up, -46.0), V(94.0, 7.0 * up, -44.0), K.along(top, 0.92)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.55, 48.0), ("Stride", "ClawB", 0.88, 95.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (1.0 if w == "Prop" else 5.0), 7.0 * up, -80.0), V(r0 + (1.0 if w == "Prop" else 7.0) - s, 7.6 * up, -94.0), V(r0 - s, 8.0 * up, -114.0)], (5.0, 2.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.0 * up, -116.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "both legs of a side together.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "it kicks in any direction.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the hump is fat, not water.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a hundred litres in ten minutes.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Dromedary",
    "premise": "Two dromedaries, lip to lip, one hump apiece.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dromedaries (Camelus dromedarius)", "kept": ["two tall rangy beasts facing, long soft lips touching", "small heads held high on a neck hanging in a deep curve", "one steep hump, very long thin legs, a thin tail"],
              "changed": ["the heart is between their lips", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Pace. Pace. Groan."},
}
