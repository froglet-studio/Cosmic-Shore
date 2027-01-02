"""The Porker: two pigs, snout to snout.

THE REAL ANIMAL (Sus domesticus): as clever as a dog, cleaner than its reputation, and unable to sweat, which is what the mud is for. The snout is a shovel with a nose in the end of it, on its own bone, and it can find a truffle a spade's length down. It has been kept for nine thousand years, and one that gets out turns back into a wild boar in a few months, hair, tusks and temper.
THE HYPERSEA'S: N = 2. Two long round barrels facing, flat round snouts touching at the heart, a dished face, big ears flopping forward over the eyes, no neck, a straight belly close to the ground, four short legs on pointed trotters, and a tail in a corkscrew.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): root. Root. Bolt.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(2.6, 3.0), P(6.0, 4.0), P(13.0, 3.6), P(19.0, 6.6), P(25.0, 13.0), P(32.0, 13.0), P(40.0, 5.0), P(50.0, -4.4), P(64.0, -5.4), P(80.0, -5.6), P(92.0, -7.0), P(100.0, -16.0), P(103.0, -28.0)], (2.4, 2.4), 4.8)          # a flat snout, a dished face, a brow, a long round back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(2.8, -6.4), P(7.0, -7.4), P(16.0, -9.0), P(25.0, -14.0), P(33.0, -23.0), P(41.0, -36.0), P(52.0, -42.0), P(66.0, -44.0), P(82.0, -43.0), P(96.0, -39.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a jaw, a jowl, a belly near the ground
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.50, 0.61, 0.72, 0.83), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(17.0 - 1.4 * math.cos(q * 2 * math.pi / 6), 1.6 + 1.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.93)[0]] + [P(104.0 + 2.3 * q, -12.0 + 5.4 * math.sin(q * 1.35)) for q in range(9)], (2.6, 1.0), 2.8, normal=out))          # a tail in a corkscrew
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.205)[0], V(22.0, 7.0 * up, 17.0), V(16.0, 10.0 * up, 14.0), V(12.0, 11.0 * up, 6.0)], (2.4, 1.2), 3.6)          # a big ear flopping forward
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.275)[0], V(29.0, 8.0 * up, 9.0), V(22.0, 11.0 * up, 5.0), V(13.0, 11.4 * up, 4.4)], (2.4, 1.2), 3.6)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.40)[0], V(48.0, 12.0 * up, -14.0), V(58.0, 17.0 * up, -25.0), V(72.0, 17.0 * up, -28.0), V(87.0, 14.0 * up, -27.0), V(97.0, 8.0 * up, -24.0), K.along(top, 0.95)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 47.0), ("Stride", "ClawB", 0.83, 92.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (0.0 if w == "Prop" else 4.0), 9.0 * up, -53.0), V(r0 + (0.0 if w == "Prop" else 5.0) - s, 9.4 * up, -60.0), V(r0 - s, 9.6 * up, -69.0)], (6.0, 2.0), 4.6, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.6 * up, -72.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "faster than it looks.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "it opens gates.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "three hundred kilograms, most of it dinner.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a shovel with a nose in it.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Porker",
    "premise": "Two pigs, snout to snout.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Domestic pigs (Sus domesticus)", "kept": ["two long round barrels facing, flat round snouts touching", "a dished face, big ears flopping forward", "four short legs on trotters, a tail in a corkscrew"],
              "changed": ["the heart is between their snouts", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Root. Root. Bolt."},
}
