"""The Macrochelys: an alligator snapping turtle, a rock with a mountain range on it, and a mouth.

THE REAL ANIMAL (Macrochelys temminckii): the heaviest turtle in the rivers of North America, up to a hundred kilos. Its shell carries three rows of peaks. It lies on the bottom with its mouth open; on its tongue is a scrap of pink flesh shaped like a worm, and it wriggles that. Things come to see. The beak is hooked at the tip and can go through a broom handle.
THE HYPERSEA'S: N = 2. In one plane, a shell with a saw-toothed edge and a row of peaks, a very large three-cornered head with a hooked beak, four thick clawed paddles, and a long tail with a saw of its own. In the other, the tallest row of peaks.

PRISMS: 3 on the shell of each side (6) + 1 on each limb (4) + 1 sting = 11.
MOTION (science): nothing. Nothing. Snap.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

CREEP = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 27.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the tallest peaks
    face = rib(f"Face{k}", None, [P(1.8, 25.4), P(14.0, 22.0), P(18.0, 28.0), P(17.4, 36.0), P(12.0, 45.0), P(7.6, 51.0), P(5.6, 53.0), P(5.4, 57.0), P(3.0, 61.0), P(0.3, 63.6)], (2.8, 1.8), 2.8)          # a three-cornered head to a hooked tip
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.56)[0]] + [P(*q) for q in loop(9.8, 42.0, 1.6, 2.0, 8)], (1.6, 1.6), 1.3))
    rim = [(12.0, 13.0), (27.0, 12.0), (38.0, 3.0), (44.0, -10.0), (46.4, -24.0), (43.0, -26.0), (47.0, -38.0), (42.0, -38.6), (43.0, -52.0), (37.0, -50.0), (35.0, -64.0), (29.0, -60.0), (23.0, -73.0), (18.0, -67.0), (10.0, -76.0), (1.6, -70.0)]          # toward the back the edge is a saw
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in rim], (2.6, 1.8), 3.0)
    limbs.append(side)
    prisms += K.plates(side, (0.22, 0.30, 0.38), (0.5, 2.1, 5.0))
    row = rib(f"Ridge{k}", f"Side{k}", [K.along(side, 0.07)[0], P(20.0, -4.0), P(23.0, -28.0), P(19.0, -52.0), K.along(side, 0.95)[0]], (1.7, 1.2), 4.4)          # a row of peaks
    limbs.append(row)
    membranes.append(K.web(side, row, 2))
    for name, t, pts, cl, ph in (("Fore", 0.20, ((44.0, 14.0), (56.0, 12.0)), ((66.0, 18.0), (68.0, 11.0), (65.0, 4.0)), 0.0), ("Hind", 0.62, ((46.0, -66.0), (55.0, -74.0)), ((64.0, -74.0), (62.0, -82.0), (55.0, -86.0)), 3.1)):
        limb = rib(f"{name}{k}", f"Side{k}", [K.along(side, t)[0]] + [P(*q) for q in pts], (4.6, 3.6), 3.0, sway=dict(CREEP, phase=ph))
        limbs.append(limb)
        prisms += K.plates(limb, (0.46,), (0.5, 2.0, 4.0))
        w = K.along(limb, 0.97)[0]
        limbs += [rib(f"{name}Claw{k}_{i}", f"{name}{k}", [w, P(*q)], (2.2, 0.4), 3.4, sway=dict(CREEP, phase=ph)) for i, q in enumerate(cl)]
    q = K.along(side, 0.985)[0]
    long = rib(f"Trail{k}", f"Side{k}", [q, P(5.6, -78.0), P(4.4, -100.0), P(2.4, -122.0), P(0.8, -138.0)], (1.9, 1.0), 4.6)          # the long tail
    limbs.append(long)
    for j in range(4):          # and the saw on it
        e = K.along(long, 0.20 + 0.18 * j)[0]
        r0, z0 = K.rz(e)[0], e[2] + S
        limbs.append(rib(f"Peak{k}_{j}", f"Trail{k}", [e, P(r0 + 4.6 - 0.7 * j, z0 - 3.4)], (3.4, 0.3), 5.0))
    dome = rib(f"Case{k}", None, [Q(1.8, 25.4), Q(8.0, 14.0), Q(16.0, -6.0), Q(18.0, -30.0), Q(12.0, -56.0), Q(1.6, -71.0)], (2.2, 1.6), 5.0)
    limbs.append(dome)
    for j in range(4):          # the tallest peaks
        e = K.along(dome, 0.18 + 0.19 * j)[0]
        r0, z0 = K.rz(e)[0], e[2] + S
        limbs.append(rib(f"Crag{k}_{j}", f"Case{k}", [e, Q(r0 + 7.0, z0 - 4.0)], (5.0, 0.3), 7.0))
membranes += [K.web("Face0", "Face1", 2), K.web("Ridge0", "Ridge1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Ridge{k}"] + [f"Peak{{k}}_{j}" for j in range(4)] + [f"Crag{{k}}_{j}" for j in range(4)] + [f"HindClaw{{k}}_{i}" for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "nothing. Nothing. That was it.", grow=[("stream", "Trail{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "it goes through a broom handle.", grow=[("blade", "ForeClaw{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["ForeClaw{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "a rock. Look closer. A larger rock.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "there is a worm in there. Come and see.", grow=[("thread", "Trail{k}", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Macrochelys",
    "premise": "A rock with a mountain range on it, and a mouth.",
    "role": "predator",
    "symmetry": N,
    "lead": 39.2,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alligator snapping turtle (Macrochelys temminckii)", "kept": ["a large three-cornered head with a hooked beak", "a shell with a saw-toothed edge and rows of peaks", "a long saw-backed tail and thick clawed limbs"],
              "changed": ["peaks above and below, because there is no up", "a sting at the end of the tail"], "vessel": "no hull is mostly mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Nothing. Nothing. Snap."},
}
