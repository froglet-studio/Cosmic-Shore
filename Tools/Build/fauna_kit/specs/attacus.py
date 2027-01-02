"""The Attacus: two Atlas moths, tail to tail.

THE REAL ANIMAL (Attacus atlas): a moth as wide as a dinner plate, with a cobra on each shoulder. The hooked tip of each front wing is a snake's head, with an eye and a mouth, and when it is disturbed it drops to the ground and flaps slowly so that the snakes writhe. It has clear windows in its wings and nobody knows what for. It has no mouth and lives a week.

THE HYPERSEA'S: N = 2. Two enormous moths seen from above, wings spread, tails to the heart, facing out: the front wings hooked at the tip like a snake's head with a solid eye in it, a solid three-cornered window in the middle of each wing, a small fat body and two broad feathered feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): make the snakes writhe.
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
    P = K.domed(a, -20.0, 5.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3, c + 4), P(7, c + 18), P(13, c + 33), P(24, c + 42), P(36, c + 42), P(45, c + 35), P(50, c + 27), P(51, c + 40), P(54, c + 46), P(62, c + 47.5), P(72, c + 47), P(80, c + 53.5), P(91, c + 54.4), P(98, c + 48), P(97, c + 41), P(90, c + 38), P(88, c + 18), P(90, c + 6), P(97, c + 4.4), P(101.0, c)], (2.6, 1.8), 5.0)          # the edge of both wings, then the head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3, c - 4), P(7, c - 18), P(13, c - 33), P(24, c - 42), P(36, c - 42), P(45, c - 35), P(50, c - 27), P(51, c - 40), P(54, c - 46), P(62, c - 47.5), P(72, c - 47), P(80, c - 53.5), P(91, c - 54.4), P(98, c - 48), P(97, c - 41), P(90, c - 38), P(88, c - 18), P(90, c - 6), P(97, c - 4.4), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # the other side
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    a = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.02)[0]] + [P(r, c + w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (54.0, 4.6), (78.0, 4.4), (93.0, 3.4))], (1.4, 1.4), 12.0, normal=out)          # a solid furred body
    b = rib(f"CoreIn{k}", f"Hind{k}", [K.along(low, 0.02)[0]] + [P(r, c - w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (54.0, 4.6), (78.0, 4.4), (93.0, 3.4))], (1.4, 1.4), 12.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3, every=4.0))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        hub = min((K.along(side, v / 160)[0] for v in range(161)), key=lambda p: math.dist(p, P(13, c + s * 33)))
        x = rib(f"Bar{k}_{i}_0", f"{name}{k}", [hub, P(19, c + s * 28), P(29, c + s * 13)], (1.2, 1.2), 9.0, normal=out)
        y = rib(f"BarIn{k}_{i}_0", f"{name}{k}", [hub, P(32, c + s * 33), P(30, c + s * 14)], (1.2, 1.2), 9.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2, every=4.0))
        hub = min((K.along(side, v / 160)[0] for v in range(161)), key=lambda p: math.dist(p, P(51, c + s * 40)))
        x = rib(f"Bar{k}_{i}_1", f"{name}{k}", [hub, P(57, c + s * 37), P(72, c + s * 17)], (1.2, 1.2), 9.0, normal=out)
        y = rib(f"BarIn{k}_{i}_1", f"{name}{k}", [hub, P(69, c + s * 42), P(73, c + s * 18)], (1.2, 1.2), 9.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2, every=4.0))
        limbs.append(rib(f"Ring{k}_{i}", f"{name}{k}", [min((K.along(side, v / 160)[0] for v in range(161)), key=lambda p: math.dist(p, P(98.0, c + s * 47.0))), P(92.0, c + s * 43.0), P(86.0, c + s * 48.0), P(91.0, c + s * 51.0)], (1.8, 2.6), 5.0, normal=out))          # the snake's eye
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [K.along(side, 0.46)[0], P(48.0, c + s * 16.0), P(52.0, c + s * 5.0)], (1.2, 1.2), 9.0, normal=out))          # the front edge of the hind wing
        x = rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.975)[0], P(106.0, c + s * 9.0), P(113.0, c + s * 19.0)], (1.0, 1.0), 8.0, normal=out, sway=WAG)          # a broad feathered feeler
        y = rib(f"MaskIn{k}_{i}", f"{name}{k}", [K.along(side, 0.955)[0], P(99.0, c + s * 12.0), P(110.0, c + s * 21.0)], (1.0, 1.0), 8.0, normal=out, sway=WAG)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2, every=4.0))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Core{k}", 3, every=4.0))
    membranes.append(K.web(f"CoreIn{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Core{k}", "CoreIn{k}", "Vein{k}_0", "Vein{k}_1"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(2)] + ["Ring{k}_0", "Ring{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the snakes writhe.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "nobody knows what for.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "has no mouth.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a week.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Attacus",
    "premise": "Two Atlas moths, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Atlas moths (Attacus atlas)", "kept": ["two enormous moths from above with their wings spread, tails to the heart, facing out", "front wings hooked at the tip like a snake head with a solid eye in it", "a solid three-cornered window in each wing, a small fat body, two broad feathered feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Make the snakes writhe."},
}
