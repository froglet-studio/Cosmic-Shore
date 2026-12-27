"""The Macrotermes: a termite queen, and everybody in the house came out of her.

THE REAL ANIMAL (Macrotermes): she had wings once, for one evening. Then she bit them off, dug a hole and began. Now she is as long as a finger and cannot walk, and her small brown head is still the size it was when she could. She lays an egg every three seconds. They have done the sums and it is about twenty thousand a day, for twenty years. The room was built round her. She has not seen the door since.
THE HYPERSEA'S: N = 2. A very small head and shoulders with three pairs of thin legs, and behind them an enormous smooth pale bag, crossed by narrow dark plates that have been stretched far apart, with six small attendants round it, each touching her.

PRISMS: 3 along each side of the bag (6) + 1 on each attendant (6) + 1 sting = 13.
MOTION (science): a slow squeeze goes down the bag. The attendants never sit.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 144.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -110.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

FUSS = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    head = rib(f"Mask{k}", None, [P(1.8, 38.4), P(5.0, 38.0), P(7.6, 32.0), P(6.4, 26.0), P(3.0, 23.6), P(7.6, 20.0), P(8.0, 10.0), P(5.0, 3.0), P(4.0, 0.0)], (2.4, 2.4), 4.0)          # still the size it was
    limbs.append(head)
    horn = rib(f"Horn{k}", f"Mask{k}", [K.along(head, 0.10)[0], P(11.0, 44.0), P(18.0, 46.0), P(25.0, 44.0)], (1.8, 1.2), 3.4)          # a string of beads
    limbs.append(horn)
    for i, (x, pts) in enumerate(((0.56, ((14.0, 24.0), (20.0, 32.0))), (0.66, ((18.0, 14.0), (27.0, 17.0))), (0.80, ((15.0, 5.0), (24.0, 2.0))))):          # legs that no longer reach the floor
        limbs.append(rib(f"Stride{k}_{i}", f"Mask{k}", [K.along(head, x)[0]] + [P(*q) for q in pts], (1.8, 0.8), 5.0, sway=dict(FUSS, phase=i * 2.0)))
    bag = rib(f"Bag{k}", f"Mask{k}", [K.along(head, 0.975)[0], P(12.0, -6.0), P(23.0, -18.0), P(30.0, -38.0), P(31.0, -60.0), P(26.0, -82.0), P(15.0, -98.0), P(1.0, -104.0)], (3.2, 2.4), 5.0)          # everybody
    limbs.append(bag)
    prisms += K.plates(bag, (0.30, 0.50, 0.72), (0.5, 2.1, 5.0))
    dome = rib(f"Dome{k}", None, [Q(1.8, 38.4), Q(4.6, 30.0), Q(5.0, 12.0), Q(4.0, 0.0), Q(18.0, -16.0), Q(25.0, -40.0), Q(25.0, -62.0), Q(18.0, -88.0), Q(1.0, -104.0)], (2.4, 2.4), 8.0)
    limbs.append(dome)
    for i, x in enumerate((0.21, 0.33, 0.45, 0.57, 0.69, 0.81)):          # dark plates, stretched far apart
        e = K.along(bag, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Bag{k}", [e, K.polar(0.55 * r0, a, z0 - 1.0), K.polar(0.3, a, z0 - 1.6)], (0.8, 6.4), 7.0, normal=out))
    for i, (x, r0, z0) in enumerate(((0.26, 34.0, -17.0), (0.50, 38.0, -46.0), (0.74, 34.0, -80.0))):          # attendants, each with a hand on her
        e = K.along(bag, x)[0]
        d = [r0 - K.rz(e)[0], z0 + 0.0 - (K.rz(e)[1] + S)]
        n = math.hypot(*d); u = [d[0] / n, d[1] / n]; v = [-u[1], u[0]]
        at = lambda f, g, r0=r0, z0=z0, u=u, v=v: P(r0 + f * u[0] + g * v[0], z0 + f * u[1] + g * v[1])
        limbs.append(rib(f"Reach{k}_{i}", f"Bag{k}", [e, at(-2.0, 0.0)], (1.2, 1.2), 5.0, sway=dict(FUSS, phase=i * 2.1)))
        small = rib(f"Maid{k}_{i}", f"Reach{k}_{i}", [at(-2.0, 0.0), at(0.0, 3.4), at(3.6, 3.0), at(5.4, 1.4), at(9.0, 4.4), at(14.0, 4.2), at(17.6, 0.0), at(14.0, -4.2), at(9.0, -4.4), at(5.4, -1.4), at(3.6, -3.0), at(0.0, -3.4), at(-2.0, 0.0)], (1.6, 1.6), 4.4, normal=out)
        limbs.append(small)
        prisms += K.plates(small, (0.50,), (0.5, 1.6, 4.0))
        for j, g in enumerate((1.0, -1.0, 1.0, -1.0)):
            limbs.append(rib(f"Prop{k}_{i}{j}", f"Maid{k}_{i}", [at(4.4, 2.0 * g), at((1.0, 1.0, 7.6, 7.6)[j], 9.0 * g)], (0.8, 0.5), 8.0))
membranes += [K.web("Mask0", "Mask1", 2), K.web("Bag0", "Bag1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Dome{k}", "Horn{k}"] + [f"Band{{k}}_{i}" for i in range(6)] + [f"Prop{{k}}_{i}{j}" for i in range(3) for j in range(4)] + [f"Reach{{k}}_{i}" for i in range(3)] + [f"Stride{{k}}_{i}" for i in range(3)]

K.stout_all(["Stride#_#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one every three seconds.", grow=[("stream", "Bag{k}", 0.4, (0.5, 0.0, -1.0), 9.0)]),
    "Charge": K.form(limbs, N, "nobody comes in who did not come out of her.", grow=[("blade", "Bag{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Maid{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "she has not seen the door in years.", grow=[("prop", "Bag{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the room was built round her.", grow=[("thread", "Bag{k}", 0.5, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Macrotermes",
    "premise": "Everybody in the house came out of her.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Termite queen (Macrotermes)", "kept": ["a very small head and shoulders on an enormous pale bag", "narrow dark plates stretched far apart", "attendants all round, each touching"],
              "changed": ["she travels, because here nothing is built round her", "a sting behind the bag"], "vessel": "no hull brings its own staff"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 7.0, "mouth_reach": 11.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "A slow squeeze goes down the bag. Nobody sits."},
}
