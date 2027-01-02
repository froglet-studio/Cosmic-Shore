"""The Waterscorpion: a flat body like a dead leaf, two folding arms held out in front to catch with, four thin legs, and a breathing tube behind as long as the rest of it.

THE REAL ANIMAL (Nepa cinerea): it hangs just under the surface with the tube in the air, being a leaf, and waits.
THE HYPERSEA'S: N = 2, seen from above. The Deathstalker has pincers and a tail in joints; this has jack-knives and a straw.

PRISMS: 1 on the arm, 2 on the leaf and 1 on a leg a side, + 1 sting = 9.
MOTION (science): it rows slowly; the arms open and wait.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

S = 3.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.12 * r)
    cap = rib(f"Cap{k}", None, [P(1.6, 1.6), P(4.0, 2.8), P(4.4, 5.6), P(3.0, 8.2), P(1.2, 9.4), P(0.2, 11.6)], (1.4, 0.9), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.34)[0]] + [P(*q) for q in loop(4.9, 5.6, 1.0, 1.1, 7)], (1.4, 1.4), 0.9)
    yoke = rib(f"Plate{k}", None, [P(1.6, 1.6), P(5.6, 2.2), P(6.6, -1.0), P(6.4, -6.0), P(8.0, -11.4), P(0.5, -12.4)], (1.5, 1.2), 1.9)
    leaf = rib(f"Leaf{k}", "Core", [P(0.5, -13.4), P(7.6, -13.0), P(9.4, -20.0), P(9.6, -30.0), P(7.6, -39.0), P(4.0, -45.4), P(1.2, -48.4)], (1.4, 1.0), 2.3)
    fold = rib(f"Fold{k}", "Core", [P(0.5, -13.4), P(4.6, -20.0), P(2.4, -27.0), P(0.5, -32.0)], (0.9, 0.7), 2.4)
    limbs += [cap, lamp, yoke, leaf, fold]
    for j, (s, r, z) in enumerate(((0.44, 3.0, -31.0), (0.60, 2.4, -37.0), (0.76, 1.6, -42.0))):          # the veins of the leaf
        limbs.append(rib(f"Vein{k}_{j}", f"Leaf{k}", [K.along(leaf, s)[0], P(0.55 * K.rz(K.along(leaf, s)[0])[0] + 0.4 * r, z + 3.4), P(r * 0.2, z)], (0.7, 0.5), 2.6))
    arm = rib(f"Arm{k}", f"Plate{k}", [K.along(yoke, 0.22)[0], P(11.0, 4.6), P(17.0, 9.6), P(20.6, 14.0)], (2.2, 2.6), 2.4, sway=FORE)
    blade = rib(f"Knife{k}", f"Arm{k}", [K.along(arm, 1.0)[0], P(19.0, 17.6), P(14.0, 17.6), P(9.4, 14.0), P(6.8, 9.4)], (2.0, 0.2), 1.9, sway=FORE)
    limbs += [arm, blade]
    for j, (z0, pts) in enumerate(((-16.0, ((15.0, -13.0), (25.0, -9.0), (32.0, -15.0), (38.0, -25.0))), (-24.0, ((18.0, -29.0), (26.0, -36.0), (29.0, -46.0), (33.0, -56.0))))):
        gait = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "phase": math.pi * (j + k)}
        walk = rib(f"Stride{k}_{j}", "Core", [P(0.6, z0)] + [U(*q) for q in pts], (1.6, 0.4), 2.6, sway=gait)
        limbs.append(walk)
        if j == 0:
            prisms += K.plates(walk, (0.58,), (0.5, 1.5, 3.4))
    tube = rib(f"Straw{k}", f"Leaf{k}", [K.along(leaf, 1.0)[0], P(1.4, -58.0), P(1.1, -70.0), P(0.6, -79.0)], (0.8, 0.5), 3.4, sway=SWING)
    limbs.append(tube)
    prisms += K.plates(yoke, (0.50,), (0.5, 1.6, 3.4)) + K.plates(leaf, (0.34, 0.60), (0.5, 1.7, 3.8))
membranes += [K.web("Plate0", "Plate1", 2), K.web("Leaf0", "Leaf1", 4)]
prisms.append(K.sting(tail, -LONG - 31.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.8, 1.3), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Fold{k}"] + [f"Vein{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a leaf going upstream.", grow=[("stream", "Stride{k}_1", 0.95, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the leaf closes.", grow=[("blade", "Leaf{k}", 0.42, (1.0, 0.0, -0.3), 6.0)], thorns=["Arm{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one leaf among several.", grow=[("prop", "Leaf{k}", 0.42, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "a very long breath.", grow=[("thread", "Stride{k}_1", 0.95, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Waterscorpion",
    "premise": "A dead leaf with folding knives in front and a breathing straw behind, as long as the rest of it. Something always comes to look at a leaf.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Water scorpion (Nepa cinerea)", "kept": ["the flat leaf of a body", "two jack-knife arms", "the long breathing tube", "thin legs"],
              "changed": ["no up: two faces the same", "a sting on the end of the straw"], "vessel": "no hull breathes through a straw"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Slow, flat and patient. Then the arms shut."},
}
