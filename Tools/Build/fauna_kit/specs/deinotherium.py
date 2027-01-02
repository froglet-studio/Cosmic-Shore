"""The Deinotherium: two hoe-tuskers, trunk tip to trunk tip.

THE REAL ANIMAL (Deinotherium giganteum): a relation of the elephants, taller than any alive now, with no tusks above at all and two below, that come out of the chin and hook down and back like a pair of picks. What they were for has been argued since 1829: digging roots, pulling down branches, stripping bark, or, in the first drawing of all, anchoring the animal to a river bank by its face while it slept in the water. It hardly changed in ten million years, so whatever it was, it worked.
THE HYPERSEA'S: N = 2. Two very tall long-legged beasts facing, trunks curling in to touch at the heart, a low flat skull, two hooked tusks curving down and back from the point of the chin, ears laid flat, a level back, a deep body on four long pillars, and a thin tail.

PRISMS: 4 along the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): reach. Hook. Pull.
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
FLAP = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, -10.0), P(14.0, -12.0), P(20.0, -3.0), P(24.0, 9.0), P(31.0, 18.0), P(41.0, 20.0), P(49.0, 14.0), P(56.0, 6.0), P(66.0, 5.0), P(80.0, 4.0), P(94.0, 1.0), P(103.0, -9.0), P(106.0, -22.0)], (2.2, 2.6), 5.0)          # the outside of a trunk, a low flat skull, a nape, a level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.6, -14.0), P(14.0, -19.0), P(24.0, -12.0), P(30.0, -2.0), P(33.0, -7.0), P(38.0, -14.0), P(46.0, -11.0), P(55.0, -20.0), P(64.0, -34.0), P(74.0, -39.0), P(88.0, -37.0), P(99.0, -32.0), K.along(top, 0.985)[0]], (2.2, 2.6), 5.0)          # the inside of the trunk, a chin, a throat, a deep belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.92, 0.97), (0.5, 1.9, 4.6)) + K.plates(low, (0.56, 0.68, 0.80), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.27)[0]] + [P(33.0 - 1.6 * math.cos(q * 2 * math.pi / 6), 9.0 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(112.0, -26.0), P(113.0, -44.0), P(110.0, -54.0)], (2.2, 1.6), 5.0))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Fang{k}_{i}", f"Hind{k}", [K.along(low, 0.355)[0], V(31.0, 3.4 * up, -21.0), V(32.0, 4.0 * up, -34.0), V(38.0, 4.0 * up, -45.0), V(46.0, 3.4 * up, -49.0)], (6.4, 1.6), 4.0))          # a tusk like a pick, down and back from the chin
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.41)[0], V(47.0, 12.0 * up, 9.0), V(50.0, 14.0 * up, -4.0), V(44.0, 11.0 * up, -10.0), V(41.0, 7.0 * up, 0.0), K.along(top, 0.36)[0]], (2.4, 2.4), 4.4, sway=FLAP)          # an ear
        limbs.append(ear)
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.54)[0], V(58.0, 13.0 * up, -12.0), V(74.0, 15.0 * up, -16.0), V(92.0, 12.0 * up, -18.0), K.along(top, 0.96)[0]], (2.2, 2.2), 7.0))
        s = 5.0 * up
        for w, c, t, r0, b in (("Prop", "Claw", 0.63, 66.0, 1.0), ("Stride", "ClawB", 0.88, 97.0, 3.0)):          # a long pillar of a leg
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + b, 8.0 * up, -62.0), V(r0 - s, 8.0 * up, -92.0)], (6.8, 4.4), 5.4, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(r0 - 6.0 - s, 8.0 * up, -95.0)], (4.4, 3.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Fang", "Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "ten million years, hardly changed.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "hook, and pull.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "taller than any alive now.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "argued about since 1829.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Deinotherium",
    "premise": "Two hoe-tuskers, trunk tip to trunk tip.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Deinotherium (Deinotherium giganteum)", "kept": ["two very tall long-legged beasts facing, trunk tips touching", "two hooked tusks curving down and back from the point of the chin", "a low flat skull, small ears, a level back, long pillars of legs"],
              "changed": ["the heart is held between their trunks", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.5, "speed_ease": 1.4, "feel": "Reach. Hook. Pull."},
}
