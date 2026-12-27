"""The Alopias: a thresher shark, half fish and half tail.

THE REAL ANIMAL (Alopias vulpinus): the upper blade of its tail is as long as all the rest of it. It swims at a shoal, stops dead, and cracks the tail over its head like a whip.
THE HYPERSEA'S: N = 2, seen from above. A small blunt-nosed shark with broad pointed fins, four slanting gill slits, and behind it two tail blades each longer than the body, swept out and back like a lyre.

PRISMS: 1 on each fin (2) + 2 down the flank (4) + 3 along each tail blade (6) + 1 sting = 13.
MOTION (science): the body hardly bends; the wave starts at the hips and arrives at the tip of the tail long afterwards.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -21.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

LASH = {"dir": [1, 0, 0], "amp": 7.5, "waves": 0.7, "pow": 1.4}
GLIDE = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 50.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(8.8, 11.6), P(11.8, 0.0), P(11.0, -16.0), P(7.6, -29.0), P(4.0, -40.0), P(2.4, -48.0)], (2.0, 1.5), 1.8)
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(8.6, 12.8), P(8.6, 18.0), P(7.2, 25.0), P(4.4, 30.6), P(0.3, 33.0)], (1.8, 1.3), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(6.6, 21.0, 0.9, 1.1, 8)], (0.9, 0.9), 0.7)          # a small eye, inside the line of the head
    limbs += [side, face, lamp]
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (0.0, -11.0, -22.0, -33.0)[j] - S, 0.95, (1.2, 1.2), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -10.0, -S - 38.0, step=3.4))
    for j in range(4):          # gill slits: bold, slanting, one behind another
        z = 6.4 - 3.0 * j
        limbs.append(rib(f"Gill{k}_{j}", f"Side{k}", [K.along(side, 0.17 + 0.045 * j)[0], P(8.4, z + 0.4), P(5.2, z + 1.8)], (1.5, 1.0), 1.8))
    root0, root1 = K.along(side, 0.33)[0], K.along(side, 0.60)[0]
    fin = rib(f"Fin{k}_0", f"Side{k}", [root0, P(20.0, -9.0), P(30.0, -17.0), P(38.0, -26.0), P(43.0, -36.0)], (1.8, 0.6), 2.2, sway=GLIDE)          # long curved fins
    hem = rib(f"Fin{k}_1", f"Side{k}", [root1, P(18.0, -26.0), P(27.0, -29.0), P(36.0, -32.6), P(43.0, -36.0)], (1.3, 0.6), 2.2, sway=GLIDE)
    limbs += [fin, hem]
    membranes.append(K.web(f"Fin{k}_0", f"Fin{k}_1", 2))
    back = [rib(f"Fin{k}_{2 + i}", f"Side{k}", [K.along(side, 0.72 + 0.07 * i)[0]] + pts, (1.0, 0.5), 2.0, sway=GLIDE) for i, pts in enumerate(([P(10.0, -34.0), P(14.0, -41.0)], [P(8.0, -38.6), P(14.0, -41.0)]))]          # small rear fins
    limbs += back
    membranes.append(K.web(f"Fin{k}_2", f"Fin{k}_3", 2))
    hip = K.along(side, 0.985)[0]
    outer = rib(f"Fluke{k}_0", f"Side{k}", [hip, P(9.0, -51.0), P(18.0, -62.0), P(25.0, -80.0), P(28.0, -100.0), P(26.0, -120.0), P(20.0, -136.0)], (2.4, 0.7), 2.6, sway=LASH)          # the great blade
    inner = rib(f"Fluke{k}_1", f"Side{k}", [hip, P(5.0, -53.0), P(11.0, -66.0), P(17.6, -83.0), P(21.4, -101.0), P(22.6, -117.0), P(24.4, -122.0), P(17.6, -127.0), P(20.0, -136.0)], (1.6, 0.7), 2.6, sway=LASH)
    limbs += [outer, inner]
    membranes.append(K.web(f"Fluke{k}_0", f"Fluke{k}_1", 3))
    prisms += K.plates(fin, (0.44,), (0.5, 1.9, 4.4)) + K.plates(side, (0.56, 0.74), (0.5, 1.9, 4.2)) + K.plates(outer, (0.22, 0.38, 0.54), (0.5, 2.0, 4.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 49.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Fin{k}_1", "Fin{k}_2", "Fin{k}_3", "Fluke{k}_1"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Gill{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the front of it went by some time ago.", grow=[("stream", "Fluke{k}_0", 0.9, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it has stopped. That was the first half of the crack.", grow=[("blade", "Fluke{k}_0", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Fin{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a modest shark with an immodest tail.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 3.4)]),
    "Space": K.form(limbs, N, "the tail arrives from yesterday.", grow=[("thread", "Fluke{k}_0", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Alopias",
    "premise": "It hits first with the part that arrives last.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common thresher (Alopias vulpinus)", "kept": ["tail blades longer than the body", "broad pointed fins", "a blunt nose", "the notch near the tip of the tail"],
              "changed": ["both blades are the long one", "no up: two faces the same", "a sting between the blades"], "vessel": "it is the vessel Thresher's namesake, not its shape"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Swim. Stop. Crack."},
}
