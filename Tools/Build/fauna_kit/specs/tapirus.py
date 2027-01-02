"""The Tapirus: two Malayan tapirs, saying hello with their noses.

THE REAL ANIMAL (Tapirus indicus, the Malayan tapir): black at both ends and white in the middle, so that by moonlight it is not an animal at all, only a pale stone. The nose is a short trunk that can pick a leaf, and under water it is a snorkel. The young are striped and spotted like a melon. They whistle to each other. They have looked very nearly like this for twenty million years, and an old story in Japan says that something of this shape eats bad dreams.
THE HYPERSEA'S: N = 2. Two stout barrel-bodied animals facing, short bent trunks touching, small round ears standing up, a back that rises towards the rump, a pale blanket round the middle with a clear edge before and behind, short sturdy legs, and hardly any tail.

PRISMS: 4 along the underside of each (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): sniff. Whistle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4}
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
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.6, 4.6), P(9.0, 6.6), P(16.0, 6.0), P(23.0, 12.0), P(32.0, 16.0), P(43.0, 15.0), P(56.0, 15.0), P(70.0, 18.0), P(83.0, 14.0), P(92.0, 3.0), P(95.0, -9.0)], (2.4, 2.0), 4.4)          # a trunk bent down, a long face, a crest, a back that rises to the rump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.6, -3.0), P(8.0, -0.4), P(11.0, -4.6), P(16.0, -8.6), P(26.0, -10.0), P(34.0, -18.0), P(45.0, -29.0), P(60.0, -33.0), P(76.0, -29.0), P(88.0, -21.0), K.along(top, 0.985)[0]], (2.4, 2.0), 4.4)          # under the trunk, a small chin, a round belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.42, 0.54, 0.66, 0.78), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(20.0 - 1.4 * math.cos(q * 2 * math.pi / 6), 4.0 + 1.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.26)[0], V(28.0, 5.0 * up, 20.0), V(31.0, 7.0 * up, 24.0), V(35.0, 6.4 * up, 21.0), K.along(top, 0.31)[0]], (2.4, 2.0), 3.0))          # a small round ear
        for w, t0, t1, r0, r1 in (("Band", 0.50, 0.50, 51.0, 49.0), ("BandB", 0.79, 0.745, 78.0, 73.0)):          # the edges of the white blanket
            limbs.append(rib(f"{w}{k}_{i}", f"Fore{k}", [K.along(top, t0)[0], V(r0, 11.0 * up, 6.0), V(0.5 * (r0 + r1), 14.0 * up, -9.0), V(r1, 10.0 * up, -24.0), K.along(low, t1)[0]], (3.0, 3.0), 6.0))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.36)[0], V(38.0, 10.0 * up, -3.0), V(62.0, 14.6 * up, -9.0), V(84.0, 10.0 * up, -6.0), K.along(top, 0.96)[0]], (1.8, 1.8), 7.0))
        s = 5.0 * up
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.47)[0], V(42.0, 8.0 * up, -40.0), V(41.0 - s, 8.0 * up, -54.0), V(41.0 - s, 8.0 * up, -70.0)], (4.6, 3.2), 5.0, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.93)[0], V(82.0, 9.0 * up, -22.0), V(80.0 + s, 8.0 * up, -40.0), V(87.0 + s, 8.0 * up, -53.0), V(84.0 + s, 8.0 * up, -70.0)], (5.0, 3.2), 5.0, sway=WALK)
        limbs += [fore, hind]
        for w, leg, r1 in (("Claw", fore, 41.0 - s), ("ClawB", hind, 84.0 + s)):          # three blunt toes
            e = K.along(leg, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(r1 - 5.0, 8.0 * up, -72.0), V(r1 - 4.0, 8.0 * up, -74.0), V(r1 + 3.0, 8.0 * up, -73.6)], (3.0, 2.4), 4.0, normal=out))
        if i == 0:
            prisms += K.plates(fore, (0.55,), (0.5, 1.8, 4.4))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.8, 3.9))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Band", "BandB", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "along the river bed, nose up.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a whistle in the dark.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pale stone. Only a stone.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "eats bad dreams.", grow=[("thread", "Prop{k}_0", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Tapirus",
    "premise": "Two Malayan tapirs, saying hello with their noses.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Malayan tapirs (Tapirus indicus)", "kept": ["two stout animals facing, short bent trunks touching", "small round ears and a back rising to the rump", "a pale blanket round the middle, short sturdy legs"],
              "changed": ["the heart is where the trunks touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sniff. Whistle."},
}
