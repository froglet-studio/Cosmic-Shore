"""The Rosalia: two alpine longhorn beetles, tail to tail.

THE REAL ANIMAL (Rosalia alpina): it spends three years as a grub inside a dead beech and about ten days as a beetle. It chooses a trunk that has been standing in the sun, and lays its eggs in a crack. Foresters cut the beeches in summer and stack them in the sun, which is exactly what it was looking for, and then in autumn they burn them.

THE HYPERSEA'S: N = 2. Two long narrow beetles seen from above, tails to the heart, facing out, with three solid bands across the wing cases, a round collar, a small head, six long legs, and two feelers longer than the beetle, sweeping out and back in great curves, with a tuft at every joint.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sit in the sun. Ten days.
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
    P = K.domed(a, -8.0, 16.0, 13.0, droop=0.5, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    wide = lambda r: 15.0 * min(1.0, ((r + 2.0) / 26.0)) ** 0.5          # half the width of the wing cases
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, -8.0 + wide(7.0)), P(20.0, -8.0 + wide(20.0)), P(40.0, 7.0), P(60.0, 7.6), P(72.0, 6.0), P(75.0, 1.0), P(82.0, 3.6), P(89.0, 0.6), P(92.0, -2.6), P(99.0, -3.0), P(103.0, -8.0)], (2.8, 1.8), 5.0)          # one edge: wing case, collar, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -8.0 - wide(7.0)), P(20.0, -8.0 - wide(20.0)), P(40.0, -23.0), P(60.0, -23.6), P(72.0, -22.0), P(75.0, -17.0), P(82.0, -19.6), P(89.0, -16.6), P(92.0, -13.4), P(99.0, -13.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -8.3, -8.0), V(46.2, -11.0, -8.0), V(71.4, -6.6, -8.0), P(84.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2)), V(46.2, -11.0, -8.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, -8.0, K.along(top, 0.66)[0], K.along(low, 0.68)[0]), (1.8, 1.8), 6.0, normal=out))          # where the wing cases end
    for q, (t0, t1) in enumerate(((0.13, 0.22), (0.33, 0.44), (0.54, 0.62))):          # three solid bands across the back
        a = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, -8.0, K.along(top, t0)[0], K.along(low, t0 + 0.015)[0]), (1.2, 1.2), 14.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, -8.0, K.along(top, t1)[0], K.along(low, t1 + 0.015)[0]), (1.2, 1.2), 14.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        run = [(108.0, 11.0), (110.0, 24.0), (101.0, 35.0), (86.0, 41.0), (68.0, 42.4), (50.0, 41.0), (34.0, 36.0)]
        horn = rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.95)[0]] + [P(r, -8.0 + s * z) for r, z in run], (3.4, 1.2), 7.0, normal=out, sway=WAG)          # a feeler longer than the beetle, sweeping back
        limbs.append(horn)
        for q, (t, r0, dr) in enumerate(((0.34, 32.0, -9.0), (0.52, 54.0, -2.0), (0.77, 82.0, 5.0))):
            root = K.along(side, t)[0]
            z0 = (15.4, 15.8, 11.6)[q]
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [root, P(r0 + 0.5 * dr, -8.0 + s * (z0 + 7.0)), P(r0 + 1.4 * dr, -8.0 + s * (z0 + 12.0)), P(r0 + 2.4 * dr, -8.0 + s * (z0 + 17.0))], (3.0, 1.0), 6.0, sway=WALK))          # a long leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)]

K.stout_all(["Mask#_#", "Stride#_#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "three years in the dark.", grow=[("stream", "Mask{k}_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "sit in the sun.", grow=[("blade", "Stride{k}_0_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "ten days.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a good dead tree.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Rosalia",
    "premise": "Two banded longhorn beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alpine longhorn beetles (Rosalia alpina)", "kept": ["two long narrow beetles from above, tails to the heart, facing out", "three solid bands across the wing cases, a round collar, a small head", "two feelers longer than the beetle sweeping out and back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit in the sun. Ten days."},
}
