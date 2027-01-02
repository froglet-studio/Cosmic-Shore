"""The Hammerkop: two hammerkops, bill to bill.

THE REAL ANIMAL (Scopus umbretta): a brown wading bird with nobody near it on the family tree. Its bill points one way and its crest the other, and the head between them is a hammer. It builds one of the largest roofed nests in the world, ten thousand sticks and a mud-lined hall, strong enough for a person to stand on, and then, some years, builds three more. Others move in: owls, snakes, ducks. It dances on its friends' backs.
THE HYPERSEA'S: N = 2. Two sturdy waders facing, deep flat bills touching at the heart, a crest as long as the bill standing straight out behind each head, a short neck, a plump body with a folded wing, a short square tail and two dark legs.

PRISMS: 4 along the back of each (8) + 1 under the breast of each (2) + 1 sting = 11.
MOTION (science): shuffle. Shuffle. Another stick.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 1.4), P(18.0, 3.6), P(25.0, 8.4), P(33.0, 10.0), P(38.0, 5.0), P(40.0, -4.0), P(45.0, -13.0), P(55.0, -18.0), P(68.0, -22.0), P(81.0, -29.0), P(93.0, -36.0), P(106.0, -42.0)], (2.6, 1.8), 5.0)          # a flat bill, a square head, a short neck, a back, a short tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, -5.4), P(18.0, -6.4), P(26.0, -7.0), P(30.0, -13.0), P(32.0, -25.0), P(38.0, -38.0), P(49.0, -48.0), P(62.0, -52.0), P(75.0, -51.0), P(87.0, -48.0), P(97.0, -48.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a deep under-bill, a throat, a round breast, the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.62, 0.72, 0.84), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.42,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(29.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 3.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    crest = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.235)[0], P(42.0, 13.0), P(53.0, 13.4), P(63.0, 10.0)], (2.4, 1.4), 4.0, normal=out)          # the claw of the hammer
    under = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.30)[0], P(46.0, 3.6), P(54.0, 6.0), P(62.4, 9.4)], (2.4, 1.4), 4.0, normal=out)
    limbs += [crest, under]
    membranes.append(K.web(crest, under, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.47)[0], V(50.0, 10.0 * up, -27.0), V(60.0, 14.0 * up, -37.0), V(74.0, 12.0 * up, -41.0), V(88.0, 6.0 * up, -42.0), V(101.0, 2.4 * up, -44.0), V(88.0, 7.0 * up, -34.0), V(72.0, 10.0 * up, -27.0), K.along(top, 0.60)[0]], (2.0, 2.0), 7.0))          # a folded wing
        s = 5.0 * up
        for w, c, t, pts, toe in (("Stride", "ClawB", 0.62, ((63.0, -62.0), (68.0, -78.0), (62.0, -100.0)), 9.0),):
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (4.0, 1.4), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (5.0, 3.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "shuffle the mud.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "claw of the hammer.", grow=[("blade", "Crest{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Case{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "ten thousand sticks.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "head of the hammer.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Hammerkop",
    "premise": "Two hammerkops, bill to bill, a hammer for a head each.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hammerkops (Scopus umbretta)", "kept": ["two sturdy waders facing, deep flat bills touching", "a crest as long as the bill standing straight out behind each head", "a short neck, a plump body with a folded wing, a short tail, two legs"],
              "changed": ["the heart is between their bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Shuffle. Shuffle. Another stick."},
}
