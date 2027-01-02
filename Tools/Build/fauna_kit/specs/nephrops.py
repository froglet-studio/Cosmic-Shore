"""The Nephrops: two Norway lobsters, tail to tail.

THE REAL ANIMAL (Nephrops norvegicus): it digs a burrow in soft mud a long way down and stands in the door at dusk. It has large black eyes shaped like kidneys, and one look at daylight ruins them for good. The females stay at home for most of the winter with the eggs. It is sold as scampi, which is the name of the tail, by people who throw the rest away.

THE HYPERSEA'S: N = 2. Two slim lobsters seen from above, broad tail fans to the heart, facing out, a banded tail behind a smooth solid shield, two very long arms reaching ahead ending in long narrow solid claws, eight walking legs, and long feelers trailing back.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stand in the door. Wait for dusk.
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
    P = K.domed(a, -9.0, 11.0, 13.0, droop=0.45, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, -1.0), P(24.0, 0.6), P(38.0, 2.0), P(52.0, 2.6), P(64.0, 0.0), P(71.0, -5.0), P(80.0, -9.0)], (2.6, 1.4), 5.0)          # one edge: tail, body, a pointed brow
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -15.0), P(24.0, -17.4), P(38.0, -19.6), P(52.0, -20.6), P(64.0, -18.0), P(71.0, -13.0), K.along(top, 0.985)[0]], (2.6, 1.4), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(38.5, -8.0, -9.0), P(70.0, -9.0)], (1.6, 1.0), 14.0, normal=out))          # the belly: what is under the back when it is seen from the side
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.86)[0], P(73.0, -2.0)], (2.6, 2.6), 2.4, normal=out))
    limbs.append(rib(f"LampIn{k}", f"Hind{k}", [K.along(low, 0.87)[0], P(73.0, -16.0)], (2.6, 2.6), 2.4, normal=out))
    for q, (t0, t1) in enumerate(((0.16, 0.24), (0.34, 0.42), (0.54, 0.86))):          # solid bands across the body
        a = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, -9.0, K.along(top, t0)[0], K.along(low, t0 + 0.06)[0]), (1.2, 1.2), 14.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, -9.0, K.along(top, t1)[0], K.along(low, t1 + 0.06)[0]), (1.2, 1.2), 14.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        arm = rib(f"Claw{k}_{i}", f"{name}{k}", [K.along(side, 0.74)[0], P(72.0, -9.0 + s * 20.0), P(86.0, -9.0 + s * 24.0), P(98.0, -9.0 + s * 22.0), P(112.0, -9.0 + s * 24.0), P(128.0, -9.0 + s * 21.0), P(146.0, -9.0 + s * 13.0)], (2.8, 1.6), 6.0, normal=out, sway=WAG)          # a long arm and the outer edge of the hand
        palm = rib(f"ClawIn{k}_{i}", f"Claw{k}_{i}", [K.along(arm, 0.52)[0], P(108.0, -9.0 + s * 14.0), P(123.0, -9.0 + s * 12.0)], (1.4, 1.4), 8.0, normal=out, sway=WAG)          # the inner edge, and the web between: a solid hand
        thumb = rib(f"Thumb{k}_{i}", f"ClawIn{k}_{i}", [K.along(palm, 0.95)[0], P(133.0, -9.0 + s * 10.0), P(143.0, -9.0 + s * 6.5)], (2.4, 1.0), 6.0, normal=out, sway=WAG)          # the thumb, open
        back = rib(f"Hand{k}_{i}", f"Claw{k}_{i}", [K.along(arm, t)[0] for t in (0.52, 0.64, 0.78)], (1.2, 1.2), 8.0, normal=out, sway=WAG)
        limbs += [arm, palm, thumb, back]
        membranes.append(K.web(back, palm, 3))
        limbs.append(rib(f"Wisp{k}_{i}", f"{name}{k}", [K.along(side, 0.96)[0], P(94.0, -9.0 + s * 22.0), P(82.0, -9.0 + s * 40.0), P(56.0, -9.0 + s * 43.6), P(26.0, -9.0 + s * 41.0)], (1.6, 0.7), 8.0, normal=out, sway=WAG))          # a long feeler, trailing back
        limbs.append(rib(f"Fan{k}_{i}", f"{name}{k}", [K.along(side, 0.02)[0], P(3.0, -9.0 + s * 17.0), P(10.0, -9.0 + s * 21.0), P(17.0, -9.0 + s * 17.0), K.along(side, 0.17)[0]], (2.0, 1.4), 5.0, normal=out))          # half of the tail fan
        for q, (t, r0, dr) in enumerate(((0.51, 41.0, -9.0), (0.60, 50.0, -2.0), (0.70, 59.0, 5.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + dr, -9.0 + s * 21.0), P(r0 + 2.0 * dr, -9.0 + s * 33.0)], (1.8, 0.8), 6.0, sway=WALK))          # a fine leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Claw#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "LampIn{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Hand", "ClawIn", "Wisp", "Fan") for i in range(2)]

K.stout_all(["Wisp#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "dusk.", grow=[("stream", "Thumb{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "stand in the door.", grow=[("blade", "Claw{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Claw{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "home for the winter.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "no daylight.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Nephrops",
    "premise": "Two Norway lobsters, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Norway lobsters (Nephrops norvegicus)", "kept": ["two slim lobsters from above, broad tail fans to the heart, facing out", "a banded tail behind a smooth solid shield, eight walking legs", "two very long arms ending in long narrow solid claws, long feelers trailing back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stand in the door. Wait for dusk."},
}
