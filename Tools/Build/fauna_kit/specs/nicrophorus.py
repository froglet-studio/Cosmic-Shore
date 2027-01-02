"""The Nicrophorus: two sexton beetles, tail to tail.

THE REAL ANIMAL (Nicrophorus vespilloides): a pair of them can smell a dead mouse from miles away. They dig the ground out from under it until it sinks, close the earth over it, shave it, and roll it into a ball, and then raise a family in it. They feed the young mouth to mouth, both parents, which almost no beetle does. If there are too many young for the mouse, they count, and there are fewer.

THE HYPERSEA'S: N = 2. Two square-cut beetles seen from above, tails to the heart, facing out, with two solid bands in zigzags across short wing cases, the tip of the tail showing behind them, a round solid shield, a big head, feelers ending in round knobs, and strong digging legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): dig. Close the earth.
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
    P = K.domed(a, -8.0, 19.0, 14.0, droop=0.7, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 0.6), P(14.0, 4.4), P(16.0, 9.0), P(30.0, 11.0), P(46.0, 10.6), P(60.0, 7.0), P(63.0, 4.0), P(69.0, 9.6), P(78.0, 9.0), P(84.0, 1.0), P(88.0, 1.6), P(96.0, 1.0), P(102.0, -4.0), P(103.0, -8.0)], (2.8, 1.8), 5.0)          # one edge: tail tip, square wing case, shield, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -16.6), P(14.0, -20.4), P(16.0, -25.0), P(30.0, -27.0), P(46.0, -26.6), P(60.0, -23.0), P(63.0, -20.0), P(69.0, -25.6), P(78.0, -25.0), P(84.0, -17.0), P(88.0, -17.6), P(96.0, -17.0), P(102.0, -12.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -8.3, -8.0), V(46.2, -11.0, -8.0), V(71.4, -6.6, -8.0), P(84.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2)), V(46.2, -11.0, -8.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [P(15.0, 7.0), P(15.0, -23.0)], (2.0, 2.0), 6.0, normal=out))          # where the wing cases stop short
    for q, (ra, rb) in enumerate(((20.0, 32.0), (43.0, 56.0))):          # two solid bands, in zigzags
        ta, tb = {0: (0.19, 0.29), 1: (0.40, 0.52)}[q]
        a = rib(f"Bar{k}_{q}", f"Fore{k}", [K.along(top, ta)[0], P(ra + 5.0, 3.0), P(ra - 1.0, -4.0), P(ra + 3.0, -8.0), P(ra - 1.0, -12.0), P(ra + 5.0, -19.0), K.along(low, ta + 0.05)[0]], (1.3, 1.3), 6.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", [K.along(top, tb)[0], P(rb - 4.0, 3.0), P(rb + 1.0, -4.0), P(rb - 3.0, -8.0), P(rb + 1.0, -12.0), P(rb - 4.0, -19.0), K.along(low, tb + 0.05)[0]], (1.3, 1.3), 6.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    a = rib(f"Case{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.60, 0.66, 0.72, 0.76)], (1.2, 1.2), 9.0, normal=out)          # a round solid shield
    b = rib(f"CaseIn{k}", f"Hind{k}", [K.along(low, t)[0] for t in (0.64, 0.69, 0.74, 0.78)], (1.2, 1.2), 9.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.94)[0], P(106.0, -8.0 + s * 15.0), P(113.0, -8.0 + s * 21.0)] + [P(116.0 + 2.8 * math.cos(x), -8.0 + s * (23.0 + 2.8 * math.sin(x))) for x in (3.6, 2.2, 0.8, -0.6, -2.0)], (1.6, 3.0), 4.0, normal=out, sway=WAG))          # a feeler with a knob on the end
        for q, (t, r0, z0, dr) in enumerate(((0.33, 33.0, 19.0, -8.0), (0.54, 57.0, 16.0, 0.0), (0.72, 80.0, 17.0, 7.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.6 * dr, -8.0 + s * (z0 + 8.0)), P(r0 + 1.8 * dr, -8.0 + s * (z0 + 13.0)), P(r0 + 3.0 * dr + (3.0 if q == 1 else 0.0), -8.0 + s * (z0 + 20.0))], (4.4, 1.4), 6.0, sway=WALK))          # a strong digging leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(2)]

K.stout_all(["Mask#_#", "Stride#_#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "dig.", grow=[("stream", "Stride{k}_0_2", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "close the earth.", grow=[("blade", "Stride{k}_0_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "they count.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a mouse, somewhere.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Nicrophorus",
    "premise": "Two sexton beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sexton beetles (Nicrophorus vespilloides)", "kept": ["two square-cut beetles from above, tails to the heart, facing out", "two solid zigzag bands across short wing cases, a round solid shield", "feelers ending in round knobs, strong digging legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Dig. Close the earth."},
}
