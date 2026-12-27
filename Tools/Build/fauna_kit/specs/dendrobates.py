"""The Dendrobates: two poison dart frogs, tail to tail.

THE REAL ANIMAL (Dendrobates tinctorius): blue, black and yellow, and about the size of the top of your thumb. It gets its poison from the ants it eats; in a tank, on flies, it is quite harmless and does not know it. The father carries the tadpoles on his back up a tree, one at a time, each to its own small pool in a leaf, and remembers which. It hops about in broad daylight, like somebody with friends in high places.

THE HYPERSEA'S: N = 2. Two small smooth frogs seen from above, tails to the heart, facing out: broad solid stripes down both sides of the back joined across by a solid bar, great round eyes at the sides of the head, bent back legs folded in a Z, and little round pads on every toe.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hop, in broad daylight.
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
    P = K.domed(a, -8.0, 19.0, 14.0, droop=0.4, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 8.0), P(12.0, c + 14.0), P(26.0, c + 17.0), P(42.0, c + 17.6), P(56.0, c + 15.0), P(68.0, c + 17.0), P(80.0, c + 15.0), P(90.0, c + 9.0), P(95.0, c)], (2.8, 1.8), 5.0)          # one edge: a smooth plump body and a broad head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 8.0), P(12.0, c - 14.0), P(26.0, c - 17.0), P(42.0, c - 17.6), P(56.0, c - 15.0), P(68.0, c - 17.0), P(80.0, c - 15.0), P(90.0, c - 9.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(15.0, -9.0, c), V(33.0, -12.0, c), V(51.0, -7.2, c), P(60.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for q, (r0, r1) in enumerate(((44.0, 50.0),)):          # a bar right across the back
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Case{k}_{i}", f"{name}{k}", [near(side, 10.0), P(24.0, c + s * 12.6), P(42.0, c + s * 13.0), P(60.0, c + s * 11.4), P(84.0, c + s * 9.0)], (1.3, 1.3), 7.0, normal=out)          # a broad stripe, solid, from the hip to over the eye
        y = rib(f"CaseIn{k}_{i}", f"{name}{k}", [near(side, 8.0), P(24.0, c + s * 7.0), P(42.0, c + s * 6.0), P(60.0, c + s * 6.0), P(84.0, c + s * 4.0)], (1.3, 1.3), 7.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
        limbs.append(rib(f"Lamp{k}_{i}", f"{name}{k}", [near(side, 68.0), P(71.0, c + s * 21.4), P(78.0, c + s * 21.4), near(side, 81.0)], (1.8, 1.8), 4.0, normal=out))          # a great eye at the side
        hip = rib(f"Stride{k}_{i}_0", f"{name}{k}", [near(side, 14.0), P(28.0, c + s * 26.0), P(42.0, c + s * 32.0), P(30.0, c + s * 34.0), P(12.0, c + s * 31.0), P(18.0, c + s * 40.0)], (4.4, 1.4), 5.0, normal=out, sway=WALK)          # a back leg, folded in a Z
        arm = rib(f"Stride{k}_{i}_1", f"{name}{k}", [near(side, 58.0), P(60.0, c + s * 27.0), P(72.0, c + s * 33.0)], (3.0, 1.4), 5.0, normal=out, sway=WALK)
        limbs += [hip, arm]
        for v, (r, z) in enumerate(((28.0, 42.0), (25.0, 36.6))):          # toes with round pads
            limbs.append(rib(f"Toe{k}_{i}_0_{v}", f"Stride{k}_{i}_0", [K.along(hip, 0.97)[0], P(r, c + s * z)], (0.8, 2.6), 4.0, normal=out, sway=WALK))
        for v, (r, z) in enumerate(((82.0, 31.0), (80.0, 38.0), (72.0, 41.0))):
            limbs.append(rib(f"Toe{k}_{i}_1_{v}", f"Stride{k}_{i}_1", [K.along(arm, 0.97)[0], P(r, c + s * z)], (0.8, 2.6), 4.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}"] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn", "Lamp") for i in range(2)] + [f"Toe{{k}}_{i}_{q}_{v}" for i in range(2) for q, v in ((0, 0), (0, 1), (1, 0), (1, 1), (1, 2))] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(1)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "friends in high places.", grow=[("stream", "Stride{k}_0_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "remembers which.", grow=[("blade", "Stride{k}_1_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is the ants.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "in broad daylight.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Dendrobates",
    "premise": "Two poison dart frogs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dyeing poison dart frogs (Dendrobates tinctorius)", "kept": ["two small smooth frogs from above, tails to the heart, facing out", "broad solid stripes down both sides of the back joined by a solid bar", "great round eyes at the sides, back legs folded in a Z, round pads on the toes"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hop, in broad daylight."},
}
