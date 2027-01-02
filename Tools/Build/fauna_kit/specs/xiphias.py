"""The Xiphias: two swordfish, sword to sword.

THE REAL ANIMAL (Xiphias gladius): it wears a flat sword as long as a third of itself, and has put it through the hulls of wooden ships. It has no teeth. It warms its eyes and its brain, and nothing else, so that it can see quicker than the squid it hunts in the cold and the dark. It can swim about as fast as anything can.

THE HYPERSEA'S: N = 2. Two swordfish side on, swords to the heart, tails out: a long straight sword, a smooth body, one tall stiff solid fin on the back, a sickle of a fin below, a big ringed eye and a new moon of a tail.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): slash.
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
    P = K.domed(a, -8.0, 28.0, 11.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, -5.0), P(24.0, -6.4), P(36.0, -7.0), P(44.0, -2.0), P(56.0, 7.0), P(68.0, 8.0), P(80.0, 1.0), P(89.0, -5.0), P(95.0, -8.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -6.6), P(24.0, -9.2), P(36.0, -11.0), P(44.0, -17.0), P(56.0, -24.0), P(68.0, -23.0), P(80.0, -16.0), P(89.0, -10.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Band{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, -21.0))), P(58.0, -40.0), P(72.0, -58.0)], (1.4, 1.0), 5.0, normal=out)          # a tall stiff fin
    y = rib(f"BandIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(65.0, -24.0))), P(67.0, -38.0), P(75.0, -57.0)], (1.4, 1.0), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 5))
    x = rib(f"Fan{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(53.0, 5.0))), P(60.0, 18.0), P(72.0, 31.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)          # a sickle below
    y = rib(f"FanIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(61.0, 8.0))), P(66.0, 18.0), P(74.0, 30.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 4))
    limbs.append(rib(f"Ring{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(44.0, -17.0))), P(45.0, -13.0), P(48.6, -14.6), P(52.0, -11.6), P(50.6, -7.6), P(46.0, -7.6), P(44.4, -11.0)], (1.8, 1.8), 3.0, normal=out))          # a big warm eye
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):          # a new moon of a tail, solid
        x = rib(f"Mask{k}_{i}", f"{name}{k}", [min((K.along(side, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(89.0, c + s * 3.0))), P(93.0, c + s * 16.0), P(107.0, c + s * 31.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)
        y = rib(f"MaskIn{k}_{i}", f"{name}{k}", [K.along(side, 0.985)[0], P(98.0, c + s * 15.0), P(108.0, c + s * 30.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Band{k}", "BandIn{k}", "Fan{k}", "FanIn{k}", "Ring{k}"]
FORMS = {
    "Time": K.form(limbs, N, "has no teeth.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "warms its eyes.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "through the hull.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a third of itself.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Xiphias",
    "premise": "Two swordfish, sword to sword.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Swordfish (Xiphias gladius)", "kept": ["two swordfish side on, swords to the heart, tails out", "a long straight sword, a tall stiff solid fin on the back, a sickle of a fin below", "a big ringed eye and a new moon of a tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Slash."},
}
