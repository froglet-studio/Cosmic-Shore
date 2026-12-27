"""The Euglena: two of them, tail to tail.

THE REAL ANIMAL (Euglena viridis): a plant that swims, or an animal that is green; it has been claimed by both sides. One cell, a long leaf of a thing full of green discs, with a red spot at the front that shades a sensor, so that by turning as it goes it knows where the light is. In the light it feeds as grass does. Shut it in the dark with something to eat and it goes pale and lives like an animal. When it is not rowing with its one whip it crawls by swelling at the middle and squeezing the swelling along.

THE HYPERSEA'S: N = 2. Two long pointed cells seen from the side, tails to the heart, facing out: a notch at the front with one long whip coming out of it, a small solid spot beside it, a solid round nucleus, and solid green discs all through an open body.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): row toward the light.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 1.2), P(16, c + 2.6), P(30, c + 7), P(48, c + 12.5), P(66, c + 14), P(82, c + 13), P(94, c + 10), P(102, c + 6), P(99.0, c)], (2.8, 1.8), 5.0)          # one edge: a long leaf, pointed at the tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 1.2), P(16, c - 2.6), P(30, c - 7), P(48, c - 12.5), P(66, c - 14), P(82, c - 13), P(94, c - 10), P(102, c - 6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    def disc(n, r0, z0, a, b, at):
        g0 = rib(f"Lobe{k}_{n}", at, [min((K.along(top if at[0] == "F" else low, i / 60)[0] for i in range(61)), key=lambda p: math.dist(p, P(r0, c + z0))), P(r0 - a * 0.7, c + z0 + b), P(r0 + a * 0.7, c + z0 + b), P(r0 + a, c + z0)], (1.0, 1.0), 5.0, normal=out)
        g1 = rib(f"LobeIn{k}_{n}", at, [K.along(g0, 0.0)[0], P(r0 - a * 0.5, c + z0 - b), P(r0 + a * 0.5, c + z0 - b), P(r0 + a, c + z0)], (1.0, 1.0), 5.0, normal=out)
        limbs.extend([g0, g1])
        membranes.append(K.web(g0, g1, 2))
    for n, (r0, z0, a, b) in enumerate(((31.0, 2.0, 5.0, 2.4), (44.0, 7.0, 5.0, 2.6), (57.0, 9.5, 5.0, 2.6), (70.0, 9.5, 5.0, 2.6), (42.0, -5.0, 5.0, 2.6), (77.0, -8.5, 5.0, 2.6))):          # the green discs
        disc(n, r0, z0, a, b, f"Fore{k}" if z0 > 0 else f"Hind{k}")
    disc(6, 59.0, -4.0, 8.5, 6.0, f"Hind{k}")          # the nucleus
    disc(7, 91.0, 4.5, 4.2, 3.0, f"Fore{k}")          # the red spot
    limbs.append(rib(f"Whip{k}", f"Hind{k}", [K.along(low, 0.985)[0], P(112.0, c - 4.0), P(120.0, c + 6.0), P(130.0, c + 2.0), P(138.0, c - 8.0), P(146.0, c - 4.0)], (2.0, 0.6), 6.0, normal=out, sway=WALK))          # the one whip
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}_{n}" for w in ("Lobe", "LobeIn") for n in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "rows to the light.", grow=[("stream", "Whip{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "sees by one spot.", grow=[("blade", "Hind{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "claimed by both sides.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "pales in the dark.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Euglena",
    "premise": "Two Euglena, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Euglena (Euglena viridis)", "kept": ["two long pointed cells, tails to the heart, facing out", "a notch at the front with one long whip and a small solid spot beside it", "a solid round nucleus and solid green discs all through an open body"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Row toward the light."},
}
