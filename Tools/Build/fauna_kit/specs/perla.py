"""The Perla: a stonefly, wings laid flat and wrapped, two long feelers in front and two long tails behind.

THE REAL ANIMAL (Perla marginata): three years as a crawler under a cold stream's stones, then a week or two in the air, mostly spent sitting down. It has four good wings and would rather walk. It only lives where the water is clean, and people check on the water by asking after it.
THE HYPERSEA'S: N = 2, seen from above. A small round head, a square flat plate behind it, six short jointed legs, two long netted wings folded back along the body with rounded ends, and two long jointed tails.

PRISMS: 4 along the outer edge of each wing (8) + 1 on the plate a side (2) + 1 sting = 11.
MOTION (science): the feelers sweep, the tails trail, the wings lift a crack and settle again; it does not commit.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -50.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

FEEL = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.6, "pow": 1.4}
LIFT = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.2, "pow": 1.3}
STEP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(6.0, 8.0), P(7.0, 11.4), P(5.4, 15.0), P(2.6, 16.6), P(0.3, 17.0)], (1.8, 1.5), 1.6)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(7.2, 11.6, 1.6, 2.0, 9)], (1.4, 1.4), 1.0))
    collar = rib(f"Collar{k}", None, [P(1.8, 8.4), P(8.0, 6.8), P(9.4, 5.0), P(8.8, -4.0), P(7.4, -6.0), P(0.3, -6.4)], (1.9, 1.6), 1.8)          # the square plate
    limbs.append(collar)
    whip = rib(f"Whip{k}", f"Face{k}", [K.along(face, 0.66)[0], P(9.0, 21.0), P(15.0, 27.0), P(25.0, 31.4), P(37.0, 32.0), P(49.0, 27.0)], (1.2, 0.4), 2.2, sway=FEEL)          # the feelers, bent well out to the side
    limbs.append(whip)
    for j, (t, pts) in enumerate(((0.42, ((15.0, 5.0), (22.0, 11.0), (28.0, 10.0))), (0.72, ((17.0, -6.0), (26.0, -8.0), (32.0, -14.0))), (0.82, ((17.0, -14.0), (27.0, -26.0), (33.0, -39.0))))):          # six legs, each with a knee
        limbs.append(rib(f"Stride{k}_{j}", f"Collar{k}", [K.along(collar, t)[0]] + [P(*q) for q in pts], (1.9, 0.8), 2.2, sway=dict(STEP, phase=3.1 * ((j + k) % 2))))
    vane = rib(f"Vane{k}", "Core", [[0, 0, -8.0 - S], P(7.0, -9.4), P(9.6, -18.0), P(10.8, -34.0), P(12.0, -52.0), P(12.4, -68.0), P(9.4, -80.0), P(4.0, -86.0), P(0.3, -87.0)], (1.9, 1.3), 2.4, sway=LIFT)          # a wing folded flat, its end round
    limbs.append(vane)
    veins = [rib(f"Vein{k}_{j}", "Core", [[0, 0, (-10.0 - 1.6 * j) - S]] + [P(*q) for q in pts], (1.0, 0.8), 3.0, sway=LIFT) for j, pts in enumerate((((5.8, -16.0), (7.4, -32.0), (8.4, -54.0), (7.0, -80.0)), ((2.6, -20.0), (3.6, -36.0), (4.2, -56.0), (3.2, -83.0))))]
    limbs += veins
    for j in range(5):          # cross veins
        s = 0.34 + 0.13 * j
        limbs.append(rib(f"Net{k}_{j}", f"Vane{k}", [K.along(vane, 0.22 + 0.105 * j)[0], K.along(veins[0], s)[0], K.along(veins[1], s)[0]], (0.8, 0.7), 2.6, sway=LIFT))
    limbs.append(rib(f"Oar{k}", "Core", [[0, 0, -LONG], P(4.0, -80.0), P(6.4, -92.0), P(10.4, -106.0), P(15.6, -122.0)], (1.5, 0.5), 2.4, sway=FEEL))          # the two long tails
    prisms += K.plates(vane, (0.27, 0.39, 0.51, 0.63), (0.5, 1.8, 4.2)) + K.plates(collar, (0.50,), (0.5, 1.6, 3.2))
membranes += [K.web("Face0", "Face1", 2), K.web("Collar0", "Collar1", 2)] + [K.web("Vein0_1", "Vein1_1", 3)] + [K.web(f"Vein{k}_0", f"Vein{k}_1", 2) for k in range(N)] + [K.web(f"Vane{k}", f"Vein{k}_0", 2) for k in range(N)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
K.stout_all(["Stride#_#", "Whip#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}"] + [f"Vein{{k}}_{j}" for j in range(2)] + [f"Net{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "two weeks of air, and it is spending them sitting.", grow=[("stream", "Vane{k}", 0.7, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "clean water has a lot of edges.", grow=[("blade", "Vane{k}", 0.45, (1.0, 0.0, -0.3), 7.0)], thorns=["Stride{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "three years under a stone puts something on you.", grow=[("prop", "Collar{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "four good wings. It has walked.", grow=[("thread", "Whip{k}", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Perla",
    "premise": "It has four good wings. It is walking.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 23.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Stonefly (Perla marginata)", "kept": ["two long netted wings folded flat", "two long feelers and two long tails", "a square plate behind the head"],
              "changed": ["no up: two faces the same", "a sting between the tails"], "vessel": "no hull folds its wings"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Walk. Stop. Think about flying."},
}
