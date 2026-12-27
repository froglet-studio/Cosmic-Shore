"""The Scottie: two Scottish terriers, beard to beard.

THE REAL ANIMAL (Canis familiaris, the Scottish terrier): the earl who kept them called them his diehards. It has a head as long as its back seems to be, eyebrows, a beard, and a coat to the ground, so that a badger who bites it gets a mouthful of hair. It walks across the game of Monopoly, and President Roosevelt gave a speech in defence of his.
THE HYPERSEA'S: N = 2. Two low square dogs facing, long brick-shaped heads with square beards hanging under them, touching at the heart by the nose, small sharp upright ears, a coat like a skirt that nearly hides the four short legs, and a tail like a carrot standing straight up.

PRISMS: 4 down the back of each (8) + 1 under the skirt of each (2) + 1 sting = 11.
MOTION (science): march. March. Disagree.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 1.6), P(15.0, 2.6), P(20.0, 6.6), P(28.0, 8.0), P(36.0, 8.0), P(41.0, 1.0), P(45.0, -9.0), P(54.0, -12.0), P(66.0, -12.0), P(77.0, -12.0), P(84.0, -17.0), P(87.0, -27.0)], (2.4, 2.4), 4.8)          # a long flat muzzle, a small step of a brow, a flat skull, a short level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.6, -6.0), P(5.4, -17.0), P(9.0, -23.0), P(15.0, -21.0), P(18.0, -12.0), P(27.0, -13.0), P(31.0, -26.0), P(33.0, -44.0), P(38.0, -55.0), P(50.0, -56.0), P(64.0, -55.0), P(78.0, -56.0), P(86.0, -50.0), P(88.0, -36.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a square beard, a throat, a coat to the ground
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.56, 0.66, 0.76, 0.95), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(22.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 1.6 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.86)[0], P(83.0, -3.0), P(84.0, 8.0), P(85.0, 19.0)], (5.0, 0.8), 4.4, sway=WAG))          # a tail like a carrot, straight up
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.29)[0], V(29.0, 4.0 * up, 14.0), V(31.0, 5.0 * up, 19.0), V(33.0, 5.4 * up, 23.0)], (2.2, 0.9), 4.0)          # a small sharp ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.37)[0], V(37.0, 4.6 * up, 12.0), V(35.6, 5.4 * up, 18.0), V(33.4, 5.4 * up, 22.4)], (2.2, 0.9), 4.0)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.54)[0], V(46.0, 9.0 * up, -20.0), V(52.0, 13.0 * up, -33.0), V(64.0, 14.0 * up, -38.0), V(76.0, 12.0 * up, -34.0), V(83.0, 7.0 * up, -26.0), K.along(top, 0.94)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.535, 41.0), ("Stride", "ClawB", 0.775, 80.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0, 7.0 * up, -60.0), V(r0 - s, 7.6 * up, -68.0)], (5.0, 3.4), 4.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 8.0 * up, -70.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "march.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "the diehards.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly coat.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "eyebrows first.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Scottie",
    "premise": "Two Scottish terriers, beard to beard, tails up.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Scottish terriers (Canis familiaris)", "kept": ["two low square dogs facing, long brick-shaped heads with square beards", "small sharp upright ears", "a coat like a skirt over four short legs, a tail like a carrot straight up"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "March. March. Disagree."},
}
