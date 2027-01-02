"""The Dilophosaurus: two double-crested hunters, jaw to jaw.

THE REAL ANIMAL (Dilophosaurus wetherilli): Jesse Williams, a Navajo man, found the first ones near Tuba City in 1940 and led the scientists to them. It was seven metres long and the largest hunter of its day in North America, which is not how the film has it: no bones say it spat, and none say it had a frill. What it did have was two thin plates of bone standing side by side along the top of its skull, as thin as a plate from the kitchen, and nobody knows what they were for.
THE HYPERSEA'S: N = 2. Two long lean hunters facing, narrow jaws with a notch behind the snout touching at the heart, two round crests standing in a V on each head, an S of a neck, clawed arms, long running legs, and a thin tail held level.

PRISMS: 4 along the back and tail of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): stalk. Stalk. Show both plates.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 1.6), P(12.0, 2.0), P(20.0, 5.0), P(28.0, 7.0), P(34.0, 4.0), P(37.0, -5.0), P(39.0, -17.0), P(46.0, -25.0), P(57.0, -26.0), P(70.0, -26.0), P(84.0, -26.0), P(98.0, -27.0), P(114.0, -25.0), P(136.0, -20.0)], (2.6, 1.8), 5.0)          # a narrow snout, a skull, an S of a neck, a level back, a long tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -5.0), P(9.0, -2.6), P(13.0, -6.6), P(22.0, -8.0), P(29.0, -9.0), P(31.0, -20.0), P(36.0, -33.0), P(44.0, -42.0), P(56.0, -46.0), P(70.0, -45.0), P(83.0, -42.0), P(96.0, -36.0), P(114.0, -31.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a notch behind the snout, a jaw, a throat, a slim belly, the root of the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.44, 0.54, 0.64, 0.80), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.44,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(24.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 1.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        plate = rib(f"Crest{k}_{i}", f"Fore{k}", [K.along(top, 0.075)[0], V(14.0, 4.0 * up, 9.0), V(19.0, 7.0 * up, 15.6), V(26.0, 9.0 * up, 18.6), V(32.0, 9.0 * up, 17.0), V(35.0, 7.0 * up, 11.0)], (2.4, 1.2), 4.0)          # one of two plates of bone
        base = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.10)[0], V(18.0, 3.0 * up, 6.6), V(26.0, 4.0 * up, 9.0), V(33.0, 4.6 * up, 8.6)], (2.0, 1.0), 4.0)
        limbs += [plate, base]
        membranes.append(K.web(plate, base, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(50.0, 8.0 * up, -33.0), V(62.0, 10.0 * up, -37.0), V(80.0, 9.0 * up, -34.0), V(94.0, 5.0 * up, -31.0), K.along(top, 0.74)[0]], (2.0, 2.0), 7.0))
        s = 5.0 * up
        for w, c, t, pts, toe in (("Prop", "Claw", 0.36, ((44.0, -50.0), (47.0, -58.0), (38.0, -64.0)), 5.0), ("Stride", "ClawB", 0.60, ((68.0, -64.0), (84.0, -82.0), (75.0, -104.0)), 10.0)):          # a slim arm; a great bent leg
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (6.0 if w == "Stride" else 3.6, 2.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "seven metres of hurry.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "three claws and a spare.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "it never spat.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "two plates, for show.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Dilophosaurus",
    "premise": "Two double-crested hunters, jaw to jaw.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dilophosaurus (Dilophosaurus wetherilli)", "kept": ["two long lean hunters facing, narrow notched jaws touching", "two round crests standing in a V on each head", "an S of a neck, clawed arms, long running legs, a thin level tail"],
              "changed": ["the heart is between their jaws", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stalk. Stalk. Show both plates."},
}
