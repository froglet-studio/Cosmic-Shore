"""The Corgi: two corgis, nose to nose.

THE REAL ANIMAL (Canis familiaris, the Pembroke Welsh corgi): a cattle dog. It drives a cow by nipping it on the heel, and it is as short as it is because the cow kicks: the hoof goes over the top. The name is Welsh for dwarf dog, and in Wales they say that the fairies ride it, and that the mark of the saddle can still be seen behind its shoulders.
THE HYPERSEA'S: N = 2. Two stout low dogs facing, fox noses touching at the heart, two enormous upright ears on each, a thick ruff and a deep chest, a round fluffy rump with no tail at all, and four stubs of legs.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): trot. Trot. Nip.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 1.4), P(16.0, 4.0), P(21.0, 10.0), P(29.0, 13.0), P(37.0, 8.0), P(43.0, -1.0), P(52.0, -5.0), P(64.0, -6.0), P(76.0, -5.0), P(85.0, -9.0), P(89.0, -18.0)], (2.4, 2.4), 4.8)          # a fox nose, a broad brow, a thick neck, a level back, a round rump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, -4.8), P(17.0, -7.0), P(25.0, -10.0), P(30.0, -20.0), P(35.0, -31.0), P(45.0, -37.0), P(57.0, -34.0), P(70.0, -33.0), P(80.0, -35.0), P(88.0, -29.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a jaw, a ruff, a deep chest near the ground, breeches
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.56, 0.66, 0.76, 0.86), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.42,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(22.5 - 1.5 * math.cos(q * 2 * math.pi / 6), 3.6 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.235)[0], V(23.0, 5.0 * up, 17.0), V(25.0, 8.0 * up, 25.0), V(28.0, 9.0 * up, 30.0)], (2.8, 1.0), 4.0)          # an enormous upright ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.385)[0], V(37.0, 7.0 * up, 14.0), V(33.0, 9.0 * up, 23.0), V(28.4, 9.0 * up, 29.4)], (2.6, 1.0), 4.0)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(47.0, 12.0 * up, -18.0), V(63.0, 12.0 * up, -20.0), V(78.0, 12.0 * up, -20.0), K.along(top, 0.96)[0]], (2.0, 2.0), 7.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.46, 43.0), ("Stride", "ClawB", 0.76, 79.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + 1.0, 8.0 * up, -42.0), V(r0 + 1.0 - s, 8.6 * up, -51.0)], (4.6, 3.4), 4.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.0 * up, -53.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.8, 3.9))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "short legs, quickly.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "nip.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "sturdier than it looks.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "ears first.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Corgi",
    "premise": "Two corgis, nose to nose, ears up.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pembroke Welsh corgis (Canis familiaris)", "kept": ["two stout low dogs facing, fox noses touching", "two enormous upright ears on each", "a round rump with no tail, four stubs of legs"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Trot. Trot. Nip."},
}
