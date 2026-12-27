"""The Meleagris: two gobblers in full strut, face to face.

THE REAL ANIMAL (Meleagris gallopavo, the wild turkey): the bare skin of its head goes red, white and blue with its mood, in seconds, and the finger of flesh over its bill, the snood, lengthens until it hangs past the tip. It struts for a hen with its tail in a fan and its wings dragging, and brothers strut together although only the eldest ever gets to breed. It sleeps in trees and can fly, for a short way, as fast as a car.
THE HYPERSEA'S: N = 2. Two great puffed birds facing, a small bare knobbed head on an S of a neck with the snood hanging over the bill, a beard of bristles on the chest, one wing dragged each side, and behind each a huge round fan of tail.

PRISMS: 3 in the fan of each (6) + 2 on the breast of each (4) + 1 sting = 11.
MOTION (science): strut. Stop. Gobble.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4}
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

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
FAN = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 3.6), P(11.0, 8.0), P(17.0, 8.0), P(21.0, 3.0), P(23.0, -6.0), P(28.0, -11.0), P(38.0, -8.0), P(50.0, -5.0), P(62.0, -8.0), P(72.0, -16.0)], (2.0, 2.0), 4.4)          # a bill, a small bare head, an S of a neck, a humped back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -0.6), P(13.0, 0.6), P(15.0, -5.0), P(16.0, -14.0), P(18.0, -26.0), P(27.0, -40.0), P(42.0, -46.0), P(57.0, -41.0), P(67.0, -29.0), K.along(top, 0.985)[0]], (2.0, 2.0), 4.4)          # a wattled throat, a great puffed breast
    limbs += [top, low]
    membranes.append(K.web(top, low, 2, every=4.0))
    prisms += K.plates(low, (0.50, 0.66), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(13.6 - 1.3 * math.cos(q * 2 * math.pi / 6), 5.0 + 1.3 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.2, normal=out))
    limbs.append(rib(f"Barb{k}", f"Fore{k}", [K.along(top, 0.09)[0], P(5.0, 7.0), P(1.6, 5.0), P(2.4, -5.0), P(3.6, -11.0)], (2.4, 1.2), 3.0))          # the snood, hanging over the bill
    limbs.append(rib(f"Tuft{k}", f"Hind{k}", [K.along(low, 0.34)[0], P(12.0, -33.0), P(12.0, -47.0)], (2.8, 0.8), 4.0))          # a beard of bristles
    root = K.along(top, 0.93)[0]
    fan = []
    for q in range(6):          # a huge round fan of tail
        g = math.radians(108.0 - q * 29.0)
        f = rib(f"Plume{k}_{q}", f"Fore{k}", [root, P(68.0 + 20.0 * math.cos(g), -16.0 + 20.0 * math.sin(g)), P(68.0 + 44.0 * math.cos(g), -16.0 + 44.0 * math.sin(g))], (1.8, 3.0), 14.0, sway=FAN)
        fan.append(f)
        if q in (3, 4, 5):
            prisms += K.plates(f, (0.80,), (0.5, 1.9, 4.6))
    limbs += fan
    membranes += [K.web(fan[q], fan[q + 1], 2, every=5.0) for q in range(5)]
    for i, up in enumerate((1.0, -1.0)):
        wing = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(30.0, 14.0 * up, -20.0), V(36.0, 20.0 * up, -40.0), V(47.0, 20.0 * up, -62.0)], (4.0, 4.0), 6.0)          # a wing dragged on the ground
        limbs.append(wing)
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(28.0, 13.0 * up, -24.0), V(44.0, 17.0 * up, -28.0), V(60.0, 10.0 * up, -25.0), K.along(top, 0.97)[0]], (2.0, 2.0), 7.0))
        s = 6.0 * up
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.66)[0], V(43.0, 5.0 * up, -56.0), V(39.0 - s, 5.0 * up, -76.0)], (2.6, 2.0), 5.0, sway=WALK)
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        for w, dr in (("Claw", -11.0), ("ClawB", 8.0)):
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(39.0 - s + dr, 5.0 * up, -78.0)], (2.0, 1.0), 4.0))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (3.2, 2.2), every=5.5)
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Barb{k}", "Tuft{k}"] + [f"Plume{{k}}_{q}" for q in range(6)] + [f"{w}{{k}}_{i}" for w in ("Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "strut, strut, stop.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "gobble!", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "puffed to twice the size.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "brothers strut together.", grow=[("thread", "Sail{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Meleagris",
    "premise": "Two gobblers in full strut, face to face.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wild turkeys (Meleagris gallopavo)", "kept": ["two great puffed birds, each with a huge round fan of tail", "a small bare head with the snood hanging over the bill", "a beard of bristles on the chest, wings dragged on the ground"],
              "changed": ["the heart is between their bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Strut. Stop. Gobble."},
}
