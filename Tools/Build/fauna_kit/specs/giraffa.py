"""The Giraffa: two giraffes, heads together, twenty feet up where nobody else is.

THE REAL ANIMAL (Giraffa, the giraffes): the neck has seven bones, the same as yours, each as long as your forearm. The heart weighs as much as a small dog and pushes blood uphill the whole way. When a giraffe lowers its head to drink, a net of vessels at the base of the skull catches the rush, or it would faint. They hum to one another at night, too low for most people to notice.
THE HYPERSEA'S: N = 2. Two giraffes facing, long necks leaning in so the muzzles touch, two knobbed horns and a leaf of an ear on each head, a sloping back, four long legs, and a tail with a tuft.

PRISMS: 4 down each neck and back (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): everything slowly. The necks sway like trees.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -110.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 4.0), P(17.0, 9.0), P(23.0, 7.0), P(28.0, -4.0), P(39.0, -28.0), P(49.0, -48.0), P(63.0, -54.0), P(80.0, -61.0), P(87.0, -73.0)], (2.4, 2.0), 4.4)          # a long face, a long neck, a sloping back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -4.0), P(16.0, -3.0), P(21.6, -8.0), P(30.0, -27.0), P(37.0, -46.0), P(38.0, -66.0), P(54.0, -74.0), P(73.0, -76.0), K.along(top, 0.985)[0]], (2.4, 2.0), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.32, 0.45, 0.58, 0.74), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.12)[0]] + [P(17.6 - 1.9 * math.cos(q * 2 * math.pi / 6), 2.6 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    tuft = rib(f"Barb{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(94.0, -84.0), P(93.0, -100.0)], (1.6, 2.6), 5.0, sway=WALK)          # a tail with a tuft
    limbs.append(tuft)
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.165)[0], V(20.0, 3.0 * up, 15.0), V(20.0, 4.0 * up, 21.0)], (1.6, 2.8), 4.0))          # a knobbed horn
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.195)[0], V(29.0, 6.0 * up, 9.0), V(34.0, 9.0 * up, 11.0)], (2.8, 0.8), 4.0))          # an ear like a leaf
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(46.0, 9.0 * up, -58.0), V(62.0, 11.0 * up, -65.0), V(78.0, 8.0 * up, -68.0), K.along(top, 0.97)[0]], (1.8, 1.8), 7.0))
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.54)[0], V(43.0, 6.0 * up, -90.0), V(42.0 - 5.0 * up, 6.0 * up, -122.0), V(37.0 - 5.0 * up, 6.0 * up, -125.0)], (3.6, 2.0), 5.0, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.97)[0], V(77.0, 6.0 * up, -91.0), V(84.0 + 4.0 * up, 6.0 * up, -103.0), V(80.0 + 4.0 * up, 6.0 * up, -122.0), V(75.0 + 4.0 * up, 6.0 * up, -125.0)], (3.6, 2.0), 5.0, sway=WALK)
        limbs += [fore, hind]
        if i == 0:
            prisms += K.plates(fore, (0.45,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (4.5, 3.1))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Barb{k}"] + [f"{w}{{k}}_{i}" for w in ("Horn", "Mask", "Flank") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "running, it looks as if it were not.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "one kick. Nobody asks for two.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the same seven bones as you.", grow=[("prop", "Fore{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "humming, too low to hear.", grow=[("thread", "Prop{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Giraffa",
    "premise": "Two giraffes, heads together, up where nobody else is.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giraffes, head to head (Giraffa)", "kept": ["two long necks leaning in, muzzles touching", "two knobbed horns and a leaf of an ear", "a sloping back and four long legs", "a tail with a tuft"],
              "changed": ["the heart is where the muzzles touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Everything slowly. The necks sway like trees."},
}
