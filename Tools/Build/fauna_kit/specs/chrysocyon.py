"""The Chrysocyon: two maned wolves, nose to nose.

THE REAL ANIMAL (Chrysocyon brachyurus): neither a wolf nor a fox and no near relation of either; a single species on a branch of its own. It stands a metre tall on legs that seem to belong to another animal, to see over the grass of the Brazilian savanna. Half of what it eats is fruit, and one fruit is named after it. It does not howl: it gives one deep bark, waits, and gives another. Its territory smells of hops, and the police have been called to look for whoever was smoking.
THE HYPERSEA'S: N = 2. Two slight dogs on stilts facing, thin fox muzzles touching at the heart, enormous upright ears, a short black mane along the nape, a short back, a white-tipped brush, and four legs twice as long as anybody expects.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): amble. Amble. Pounce, straight up.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 1.0), P(15.0, 2.6), P(20.0, 7.0), P(27.0, 9.0), P(32.0, 5.0), P(35.0, 3.0), P(40.0, -4.0), P(45.0, -9.0), P(52.0, -11.0), P(62.0, -14.0), P(74.0, -14.0), P(84.0, -18.0), P(89.0, -27.0)], (2.4, 2.2), 4.8)          # a thin fox muzzle, a brow, a nape with a mane, a short back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -5.6), P(17.0, -7.0), P(26.0, -8.0), P(32.0, -16.0), P(37.0, -28.0), P(45.0, -36.0), P(56.0, -35.0), P(68.0, -32.0), P(80.0, -34.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a jaw, a slim throat, a narrow chest, a tucked belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.58, 0.68, 0.78, 0.89), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.60,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(19.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 1.4 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(95.0, -30.0), P(100.0, -42.0), P(102.0, -56.0)], (3.0, 4.6), 5.0, sway=WAG))          # a brush
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.19)[0], V(21.0, 5.0 * up, 15.0), V(23.0, 8.0 * up, 24.0), V(27.0, 9.0 * up, 30.0)], (2.4, 1.0), 4.0)          # an enormous ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.295)[0], V(33.0, 6.0 * up, 13.0), V(31.6, 8.6 * up, 22.0), V(27.4, 9.0 * up, 29.4)], (2.4, 1.0), 4.0)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(46.0, 8.0 * up, -17.0), V(53.0, 10.0 * up, -24.0), V(64.0, 10.0 * up, -26.0), V(76.0, 9.0 * up, -25.0), V(83.0, 6.0 * up, -24.0), K.along(top, 0.95)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 43.0), ("Stride", "ClawB", 0.82, 82.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (0.0 if w == "Prop" else 2.0), 6.0 * up, -56.0), V(r0 + (0.0 if w == "Prop" else 6.0) - s * 0.5, 6.6 * up, -76.0), V(r0 + (0.0 if w == "Prop" else 4.0) - s, 7.0 * up, -112.0)], (5.0, 1.8), 5.4, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 7.6 * up, -115.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "two legs of a side together.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "it pounces from above.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "half of it is legs.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one bark, and wait.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Chrysocyon",
    "premise": "Two maned wolves on stilts, nose to nose.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Maned wolves (Chrysocyon brachyurus)", "kept": ["two slight dogs on stilts facing, thin fox muzzles touching", "enormous upright ears and a mane along the nape", "four legs twice as long as anybody expects, a short brush"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Amble. Amble. Pounce, straight up."},
}
