"""The Litocranius: two gerenuks standing up on their hind legs at one tree.

THE REAL ANIMAL (Litocranius walleri, the gerenuk): its name means giraffe-necked in Somali. It stands straight up on its hind legs, with nothing to hold on to, and walks about like that round a thorn tree, eating what no other gazelle can reach. The hip joint is made for it. It gets all its water out of leaves, and may never drink in its life.
THE HYPERSEA'S: N = 2. Two very slender gazelles upright on opposite sides of one trunk, muzzles at the same leaf, a tiny head with wide ears and two lyre horns, a neck as long and thin as an arm, forelegs folded in the air, a slim body, and long straight hind legs together below.

PRISMS: 4 down the belly of each (8) + 1 down one hind leg of each (2) + 1 sting = 11.
MOTION (science): reach. Reach a little more.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 148.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -118.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

SWAY = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 1.6), P(15.0, 4.6), P(21.0, 3.0), P(22.0, -4.0), P(22.0, -18.0), P(23.0, -34.0), P(26.0, -46.0), P(36.0, -53.0), P(44.0, -65.0), P(47.0, -79.0), P(42.0, -90.0)], (2.4, 2.4), 4.2)          # a small wedge of a head, a very long neck, a slim straight back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -3.4), P(13.0, -5.0), P(16.4, -8.0), P(17.4, -18.0), P(17.2, -34.0), P(16.0, -46.0), P(17.0, -57.0), P(23.0, -69.0), P(30.0, -80.0), P(36.0, -87.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.2)          # a chin, a throat, a chest, a tucked belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.62, 0.71, 0.80, 0.89), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.11)[0]] + [P(13.0 - 1.4 * math.cos(q * 2 * math.pi / 6), 0.6 + 1.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(51.0, -91.0), P(53.0, -101.0)], (2.0, 1.4), 4.0))          # a short tail with a tuft
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.145)[0], V(18.0, 4.0 * up, 14.0), V(25.0, 7.0 * up, 19.0), V(28.0, 5.0 * up, 26.0)], (3.0, 0.9), 3.0))          # a lyre horn
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.20)[0], V(25.0, 9.0 * up, 9.0), V(31.0, 14.0 * up, 7.0), V(28.0, 8.0 * up, 1.0), K.along(top, 0.235)[0]], (2.4, 2.0), 3.4))          # a wide ear
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.57)[0], V(28.0, 9.0 * up, -58.0), V(35.0, 9.6 * up, -74.0), K.along(top, 0.96)[0]], (2.0, 2.0), 6.0))
        fore = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.53)[0], V(12.0, 5.0 * up, -61.0 - 3.0 * up), V(5.6, 5.0 * up, -48.0 - 3.0 * up), V(4.6, 5.0 * up, -62.0 - 3.0 * up)], (2.8, 1.8), 4.4, sway=SWAY)          # a foreleg folded in the air
        hind = rib(f"Stride{k}_{i}", f"Fore{k}", [K.along(top, 0.955)[0], V(34.0, 6.0 * up, -97.0), V(40.0 + 3.0 * up, 6.0 * up, -110.0), V(32.0 + 3.0 * up, 6.0 * up, -138.0)], (4.4, 1.8), 5.0, sway=SWAY)          # a long straight hind leg
        limbs += [fore, hind]
        e = K.along(hind, 0.985)[0]
        limbs.append(rib(f"Claw{k}_{i}", hind["name"], [e, V(28.0 + 3.0 * up, 6.0 * up, -141.0)], (2.4, 1.4), 3.6))
        if i == 0:
            prisms += K.plates(hind, (0.55,), (0.5, 1.6, 4.4))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.5, 3.7))
prisms.append(K.sting(tail, -LONG - 7.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "round and round the tree, upright.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "reach.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "never drinks in its life.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "what no other gazelle can reach.", grow=[("thread", "Fore{k}", 0.4, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Litocranius",
    "premise": "Two gerenuks standing up on their hind legs at one tree.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gerenuks (Litocranius walleri)", "kept": ["two very slender gazelles upright on opposite sides of one trunk", "a tiny head with wide ears and lyre horns on a very long thin neck", "forelegs folded in the air, long straight hind legs below"],
              "changed": ["the heart is the leaf they both reach", "the trunk is the sting"], "vessel": "no hull stands on its hind legs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Reach. Reach a little more."},
}
