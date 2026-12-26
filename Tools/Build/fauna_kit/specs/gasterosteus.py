"""The Gasterosteus: two sticklebacks, snout to snout.

THE REAL ANIMAL (Gasterosteus aculeatus): in spring the male goes red underneath and builds a house: a tunnel of weed, glued with a thread from his own kidneys. Then he dances a zigzag at anyone who passes. She swims in, and out of the other side, and he sends her away and brings up the family by himself, fanning water through the door. One kept in a window attacked the post van each morning, because it was red.
THE HYPERSEA'S: N = 2. Two small spindles of fish facing, three tall spines standing up along each back, with nothing between them, one more below, a row of armour plates down the side, and a waist of a tail as thin as a stalk before the fan.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): zig. Zag. Come and see the house.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 4.0), P(22.0, 9.6), P(36.0, 12.0), P(50.0, 11.0), P(64.0, 7.0), P(78.0, 1.0), P(90.0, -3.0), P(106.0, -4.4)], (2.4, 1.6), 5.0)          # a spindle, and a stalk
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -5.0), P(16.0, -11.0), P(29.0, -18.0), P(43.0, -20.0), P(57.0, -17.6), P(71.0, -12.6), P(84.0, -8.6), P(96.0, -7.4), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # a red belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.35, 0.46, 0.57), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.84,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(14.0 - 3.0 * math.cos(q * 2 * math.pi / 7), 0.4 + 3.0 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    for q, (t, dr, dz) in enumerate(((0.29, 7.0, 21.0), (0.44, 9.0, 21.0), (0.60, 5.0, 8.0))):          # the spines, each on its own
        p, g = K.along(top, t)[0], K.along(top, t + 0.045)[0]
        limbs.append(rib(f"Crest{k}_{q}", f"Fore{k}", [p, [x + y for x, y in zip(p, P(dr, dz))], g], (2.6, 1.8), 3.0, normal=out))
    sail = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.66)[0], P(76.0, 13.0), P(86.0, 9.0), P(93.0, 1.6)], (2.2, 1.0), 5.0, normal=out)          # the soft fin
    foot = rib(f"CaseIn{k}", f"Fore{k}", [K.along(top, 0.70)[0], P(82.0, 2.0), P(92.0, 0.0)], (1.4, 0.8), 5.0, normal=out)
    vent = rib(f"Wake{k}", f"Hind{k}", [K.along(low, 0.62)[0], P(78.0, -22.0), P(88.0, -19.0), P(94.0, -12.0)], (2.2, 1.0), 5.0, normal=out)
    seam = rib(f"WakeIn{k}", f"Hind{k}", [K.along(low, 0.68)[0], P(84.0, -11.4), P(93.0, -10.4)], (1.4, 0.8), 5.0, normal=out)
    fan = rib(f"Claw{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(114.0, 5.0), P(124.0, 8.0), P(121.0, -5.0), P(124.0, -18.0), P(114.0, -14.0), K.along(low, 0.96)[0]], (2.4, 1.8), 5.0, normal=out, sway=WAG)          # the fan
    limbs += [sail, foot, vent, seam, fan]
    membranes.append(K.web(sail, foot, 2))
    membranes.append(K.web(vent, seam, 2))
    for q, z in enumerate((2.6, -4.6, -12.0)):
        limbs.append(rib(f"Quill{k}_{q}", f"Fore{k}", [K.along(top, 0.985)[0], P(114.0, z * 0.7 - 1.0), P(121.0, z)], (1.6, 0.8), 6.0, normal=out, sway=WAG))
    limbs.append(rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.20)[0], P(27.0, 0.0), P(26.0, -9.0), K.along(low, 0.235)[0]], (2.0, 1.4), 5.0, normal=out))          # a gill
    for q, (r0, a, b) in enumerate(((35.0, 6.0, -9.0), (43.0, 5.4, -9.0), (51.0, 4.0, -8.0), (59.0, 2.0, -7.4), (67.0, 0.0, -7.0))):          # armour plates down the side
        limbs.append(rib(f"Prop{k}_{q}", f"Fore{k}", [K.along(top, 0.30 + 0.075 * q)[0], P(r0, a), P(r0 + 2.4, (a + b) / 2), P(r0, b)], (2.6, 1.4), 5.0, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Barb{k}_{i}", f"Hind{k}", [K.along(low, 0.40)[0], V(44.0, 6.0 * up, -27.0), V(53.0, 11.0 * up, -34.0)], (3.2, 1.0), 4.0))          # a spine below
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.26)[0], V(33.0, 8.0 * up, -6.0), V(44.0, 16.0 * up, -5.0)], (3.2, 1.2), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "CaseIn{k}", "WakeIn{k}", "Fringe{k}"] + [f"Quill{{k}}_{q}" for q in range(3)] + [f"Prop{{k}}_{q}" for q in range(5)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "attack the post van.", grow=[("stream", "Barb{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "three good reasons.", grow=[("blade", "Mask{k}_0", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "red underneath.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "come and see the house.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Gasterosteus",
    "premise": "Two sticklebacks, snout to snout.",
    "role": "predator",
    "symmetry": N,
    "lead": 33.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Three-spined sticklebacks (Gasterosteus aculeatus)", "kept": ["two small spindles of fish facing, big eyes", "three tall spines standing apart along each back, one more below", "armour plates down the side, a tail stalk as thin as a wrist, a fan"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Zig. Zag. Come and see the house."},
}
