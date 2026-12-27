"""The Protoceratops: two sheep-sized dinosaurs, beak to beak.

THE REAL ANIMAL (Protoceratops andrewsi): the commonest dinosaur of the Gobi, so many of them that they are called the sheep of the Cretaceous. It has the frill and the parrot's beak of its famous cousins and none of the horns. One was found with a Velociraptor's arm in its jaws and the Velociraptor's claw in its neck; a dune had come down on both. It is said that griffins began with somebody finding one of these, a beaked skull and four legs, on the road to the gold.
THE HYPERSEA'S: N = 2. Two stout low beasts facing, deep hooked beaks touching at the heart, a tall plain frill standing up behind each head with no horn anywhere, cheeks drawn out to a point, four short sturdy legs, and a deep tail.

PRISMS: 4 along the back and tail of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): crop. Crop. Shove.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 5.0), P(12.0, 8.0), P(20.0, 11.0), P(27.0, 17.0), P(34.0, 26.0), P(41.0, 30.0), P(46.0, 25.0), P(45.0, 12.0), P(44.0, 0.0), P(54.0, -4.0), P(68.0, -3.0), P(80.0, -5.0), P(94.0, -10.0), P(110.0, -17.0), P(124.0, -24.0)], (2.6, 1.8), 5.0)          # a beak, a face rising to a tall plain frill, a notch, a round back, a tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.6, -9.0), P(9.0, -10.0), P(18.0, -12.0), P(27.0, -18.0), P(33.0, -13.0), P(41.0, -20.0), P(49.0, -32.0), P(62.0, -36.0), P(76.0, -34.0), P(89.0, -28.0), P(106.0, -27.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # the hook of the beak, a jaw, a pointed cheek, a deep chest and belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.66, 0.75, 0.84, 0.94), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.52,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.135)[0]] + [P(20.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 4.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.30)[0], V(40.0, 12.0 * up, 24.0), V(44.0, 17.0 * up, 12.0), V(42.0, 14.0 * up, 0.0), V(33.0, 8.0 * up, -8.0)], (2.4, 1.6), 5.0))          # the frill's own width
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.57)[0], V(56.0, 14.0 * up, -20.0), V(74.0, 14.0 * up, -20.0), V(92.0, 8.0 * up, -19.0), K.along(top, 0.90)[0]], (2.0, 2.0), 7.0))
        s = 5.0 * up
        for w, c, t, pts, toe in (("Prop", "Claw", 0.55, ((56.0, -46.0), (50.0, -54.0), (52.0, -63.0)), 6.0), ("Stride", "ClawB", 0.73, ((80.0, -45.0), (89.0, -53.0), (84.0, -64.0)), 9.0)):          # four short sturdy legs
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (6.0 if w == "Stride" else 5.0, 3.0), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the sheep of the Cretaceous.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "it bit the arm and held on.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a dune came down on both.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "where griffins came from.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Protoceratops",
    "premise": "Two stout frilled beasts, beak to beak, with no horn between them.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Protoceratops (Protoceratops andrewsi)", "kept": ["two stout low beasts facing, deep hooked beaks touching", "a tall plain frill and no horn anywhere", "pointed cheeks, four short sturdy legs, a deep tail"],
              "changed": ["the heart is between their beaks", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Crop. Crop. Shove."},
}
