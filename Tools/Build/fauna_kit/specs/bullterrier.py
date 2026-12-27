"""The BullTerrier: two bull terriers, nose to nose.

THE REAL ANIMAL (Canis familiaris, the bull terrier): the only dog with a head shaped like an egg. There is no step between brow and nose: one curve runs from the ears down over the end of the face, as though it had been drawn by somebody who had only been told about dogs. It was bred for a gentleman of 1860 to be seen with, and is now chiefly a clown that weighs thirty kilograms.
THE HYPERSEA'S: N = 2. Two solid dogs facing, long egg-shaped heads touching at the heart, small pointed ears close together on top, a thick arched neck, a barrel of a chest, straight legs, and a tail like a whip held level.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): stand. Stare. Tear round the room.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 4.0), P(11.0, 10.6), P(19.0, 15.6), P(28.0, 17.6), P(35.0, 16.0), P(41.0, 9.0), P(47.0, 0.0), P(55.0, -5.0), P(66.0, -6.0), P(78.0, -6.0), P(88.0, -10.0), P(93.0, -19.0)], (2.4, 2.4), 4.8)          # one egg-shaped curve from nose to ears, an arched neck, a short level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -6.0), P(13.0, -7.6), P(23.0, -7.0), P(30.0, -9.0), P(35.0, -20.0), P(41.0, -34.0), P(51.0, -39.0), P(64.0, -35.0), P(77.0, -31.0), P(89.0, -33.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a strong jaw, a throat, a barrel of a chest, a tucked belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.62, 0.71, 0.80, 0.90), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(20.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 9.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.90)[0], P(101.0, -8.0), P(111.0, -7.0), P(121.0, -8.0)], (3.4, 0.9), 5.0, sway=WAG))          # a whip of a tail held level
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.275)[0], V(29.0, 4.0 * up, 23.0), V(31.0, 5.0 * up, 28.0), V(33.0, 5.4 * up, 30.6)], (2.2, 0.9), 4.0)          # a small pointed ear
        edge = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.345)[0], V(36.4, 4.6 * up, 20.0), V(35.0, 5.4 * up, 26.0), V(33.4, 5.4 * up, 30.0)], (2.2, 0.9), 4.0)
        limbs += [ear, edge]
        membranes.append(K.web(ear, edge, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.51)[0], V(48.0, 10.0 * up, -14.0), V(54.0, 14.0 * up, -23.0), V(66.0, 13.0 * up, -25.0), V(78.0, 11.0 * up, -23.0), V(87.0, 7.0 * up, -20.0), K.along(top, 0.93)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 46.0), ("Stride", "ClawB", 0.80, 86.0)):          # an absurdly short leg with a broad paw
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + (1.0 if w == "Prop" else 5.0), 8.0 * up, -54.0), V(r0 + (1.0 if w == "Prop" else 6.0) - s, 8.4 * up, -63.0), V(r0 - s, 8.6 * up, -75.0)], (5.0, 2.8), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, 9.0 * up, -78.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "round and round the room.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "it does not let go.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "thirty kilograms of clown.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one curve from ears to nose.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "BullTerrier",
    "premise": "Two bull terriers, nose to nose, heads like eggs.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bull terriers (Canis familiaris)", "kept": ["two solid dogs facing, egg-shaped heads touching", "small pointed ears close together on top", "a thick arched neck, a barrel of a chest, a whip of a tail held level"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 21.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Stand. Stare. Tear round the room."},
}
