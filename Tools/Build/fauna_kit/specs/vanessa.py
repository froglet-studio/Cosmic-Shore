"""The Vanessa: two red admirals, tail to tail.

THE REAL ANIMAL (Vanessa atalanta): it cannot live through a northern winter, so every one you see in the north has flown there, or its mother did. It likes a rotten plum better than any flower and gets drunk on it. It will come and stand on your sleeve, for the salt, and it comes back to the same post at the end of every afternoon to fight with whoever is on it, including, if necessary, you.

THE HYPERSEA'S: N = 2. Two butterflies with their wings spread flat, tails to the heart, facing out, one broad solid band slanting across each front wing and one round the edge of each back wing, a small solid patch at each wing tip, a scalloped outline, a solid furred body and two knobbed feelers.

PRISMS: 4 along the edge of one wing of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sun on a post. Up. Back to the post.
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
    P = K.domed(a, -20.0, 5.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted: a domed back, wings held in a V
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, c + 12.0), P(8.0, c + 24.0), P(13.0, c + 34.0), P(17.0, c + 34.0), P(24.0, c + 41.0), P(35.0, c + 41.0), P(42.0, c + 34.0), P(45.0, c + 44.0), P(54.0, c + 44.0), P(60.0, c + 53.0), P(74.0, c + 53.6), P(77.0, c + 42.0), P(73.0, c + 24.0), P(64.0, c + 7.0), P(70.0, c + 5.0), P(77.0, c + 4.6), P(81.0, c)], (2.6, 1.8), 5.0)          # the edge of two wings, and half a head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, c - 12.0), P(8.0, c - 24.0), P(13.0, c - 34.0), P(17.0, c - 34.0), P(24.0, c - 41.0), P(35.0, c - 41.0), P(42.0, c - 34.0), P(45.0, c - 44.0), P(54.0, c - 44.0), P(60.0, c - 53.0), P(74.0, c - 53.6), P(77.0, c - 42.0), P(73.0, c - 24.0), P(64.0, c - 7.0), P(70.0, c - 5.0), P(77.0, c - 4.6), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # and the other two
    limbs += [top, low]
    prisms += K.plates(low, (0.20, 0.27, 0.34, 0.41), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.93)[0], K.along(low, 0.935)[0]], (1.8, 1.8), 6.0, normal=out))          # the neck
    a = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.02)[0]] + [P(r, c + w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)          # a solid furred body
    b = rib(f"CoreIn{k}", f"Hind{k}", [K.along(low, 0.02)[0]] + [P(r, c - w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 5))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        x = rib(f"Bar{k}_{i}", f"{name}{k}", [K.along(side, 0.765)[0], P(65.0, c + s * 31.0), P(55.0, c + s * 37.0), K.along(side, 0.44)[0]], (1.3, 1.3), 7.0, normal=out)          # one broad band slanting across the front wing
        y = rib(f"BarIn{k}_{i}", f"{name}{k}", [K.along(side, 0.815)[0], P(62.0, c + s * 22.0), P(51.0, c + s * 29.0), K.along(side, 0.40)[0]], (1.3, 1.3), 7.0, normal=out)
        u = rib(f"Fan{k}_{i}", f"{name}{k}", [K.along(side, t)[0] for t in (0.075, 0.13, 0.19, 0.25, 0.31)], (1.2, 1.2), 7.0, normal=out)          # and one round the edge of the back wing
        v = rib(f"FanIn{k}_{i}", f"{name}{k}", [K.along(side, 0.07)[0], P(15.0, c + s * 25.0), P(20.0, c + s * 28.0), P(26.0, c + s * 33.0), K.along(side, 0.32)[0]], (1.2, 1.2), 7.0, normal=out)
        limbs += [x, y, u, v]
        membranes += [K.web(x, y, 4), K.web(u, v, 4)]
        for q, (t0, t1) in enumerate(((0.575, 0.625),)):          # a small patch at the tip
            g = rib(f"Spot{k}_{i}_{q}", f"{name}{k}", [K.along(side, t0)[0], P(63.0 + 5.0 * q, c + s * (45.0 - 2.0 * q))], (1.2, 1.2), 7.0, normal=out)
            h = rib(f"SpotIn{k}_{i}_{q}", f"{name}{k}", [K.along(side, t1)[0], P(67.0 + 5.0 * q, c + s * (46.0 - 3.0 * q))], (1.2, 1.2), 7.0, normal=out)
            limbs += [g, h]
            membranes.append(K.web(g, h, 2))
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [K.along(side, 0.38)[0], P(45.0, c + s * 19.0), P(49.0, c + s * 5.0)], (1.6, 1.6), 9.0, normal=out))          # where the front wing lies over the back one
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.975)[0], P(90.0, c + s * 9.0), P(101.0, c + s * 17.0), P(105.0, c + s * 20.0)], (1.2, 2.6), 6.0, normal=out, sway=WAG))          # a feeler with a knob on the end
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Core{k}", 2, every=9.0))          # each wing to the body, so the notch between the wings stays open
    membranes.append(K.web(f"CoreIn{k}", f"Hind{k}", 2, every=9.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Core{k}", "CoreIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Spot", "SpotIn") for i in range(2) for q in range(1)] + [f"{w}{{k}}_{i}" for w in ("Bar", "BarIn", "Fan", "FanIn", "Vein") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a rotten plum.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "back to the post.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "from the south.", grow=[("prop", "Hind{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "my post.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Vanessa",
    "premise": "Two red admirals, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red admirals (Vanessa atalanta)", "kept": ["two butterflies with wings spread, tails to the heart, facing out", "one broad solid band slanting across each front wing", "a solid band round the edge of each back wing, a small solid patch at each tip"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sun on a post. Up. Back to the post."},
}
