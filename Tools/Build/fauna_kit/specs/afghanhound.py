"""The AfghanHound: two Afghan hounds, nose to nose.

THE REAL ANIMAL (Canis familiaris, the Afghan hound): a hunting dog of the high Afghan plateaus, built to run down a gazelle over broken ground in a coat like a shampoo advertisement. It is one of the oldest kinds of dog there are. A list that ranked breeds by how readily they obey put it last, which its owners say measures the wrong animal. It was the first dog ever cloned, and Snuppy, the clone, had puppies.
THE HYPERSEA'S: N = 2. Two tall narrow dogs facing, long thin muzzles touching at the heart, silk falling from each ear past the jaw, a high proud neck, a deep narrow chest and tucked waist, long silk trousers on all four legs, and a thin tail carried high with a ring at the end of it.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): float. Float. Did you call? No.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 0.6), P(16.0, 2.0), P(21.0, 5.6), P(28.0, 7.4), P(34.0, 4.0), P(38.0, -8.0), P(43.0, -21.0), P(50.0, -28.0), P(60.0, -29.0), P(72.0, -28.0), P(81.0, -27.0), P(88.0, -32.0), P(91.0, -42.0)], (2.4, 2.2), 4.8)          # a long thin muzzle, a topknot, a high neck, a level back with hips
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -5.0), P(16.0, -5.6), P(22.0, -7.0), P(27.0, -16.0), P(32.0, -30.0), P(38.0, -46.0), P(47.0, -54.0), P(58.0, -52.0), P(70.0, -44.0), P(82.0, -44.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a jaw, a long throat, a deep chest, a tucked waist
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.50, 0.60, 0.70, 0.80), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.60,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(20.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 0.6 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.885)[0], P(95.0, -22.0), P(99.0, -9.0), P(97.0, 1.0), P(91.0, 2.6), P(88.6, -3.0), P(92.6, -6.6)], (2.0, 1.0), 4.0, sway=WAG))          # a thin tail with a ring at its end
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.20)[0], V(23.0, 6.0 * up, -2.0), V(21.0, 8.0 * up, -14.0), V(19.0, 8.0 * up, -27.0)], (2.2, 1.6), 4.0)          # silk falling from the ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.265)[0], V(30.0, 6.6 * up, -4.0), V(27.6, 9.0 * up, -16.0), V(23.0, 8.4 * up, -29.0)], (2.2, 1.6), 4.0)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(49.0, 7.0 * up, -36.0), V(56.0, 9.0 * up, -42.0), V(66.0, 8.0 * up, -40.0), V(77.0, 8.0 * up, -37.0), V(85.0, 5.0 * up, -37.0), K.along(top, 0.955)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.52, 45.0), ("Stride", "ClawB", 0.87, 83.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (0.0 if w == "Prop" else 3.0), 6.0 * up, -66.0), V(r0 + (0.0 if w == "Prop" else 7.0) - s * 0.5, 6.6 * up, -84.0), V(r0 + (0.0 if w == "Prop" else 4.0) - s, 7.0 * up, -108.0)], (6.0, 7.6), 5.4, sway=WALK)          # a trouser of silk
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 7.6 * up, -111.0)], (5.0, 3.0), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "silk trousers.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "over broken ground.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deep narrow chest.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "last on the list.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "AfghanHound",
    "premise": "Two Afghan hounds, nose to nose, all silk.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Afghan hounds (Canis familiaris)", "kept": ["two tall narrow dogs facing, long thin muzzles touching", "silk falling from the ears past the jaw, a high neck, a tucked waist", "silk trousers on four long legs, a thin tail with a ring at its end"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Float. Float. Did you call? No."},
}
