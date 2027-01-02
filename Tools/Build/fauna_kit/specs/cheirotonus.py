"""The Cheirotonus: the long-armed chafer, a neat round beetle with somebody else's arms.

THE REAL ANIMAL (Cheirotonus jansoni): the male's forelegs are longer than all the rest of it, toothed inside and hooked at the end. It uses them to hold a sap hole against all comers.
THE HYPERSEA'S: N = 2, seen from above. A round domed shell with a seam, a square toothed collar, a small face, two tremendous arms bowed forward to a hook, four ordinary legs.

PRISMS: 2 along each arm (4) + 3 round the shell a side (6) + 1 sting = 11.
MOTION (science): the arms feel ahead, first one then the other; the rest just walks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [0.5, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 40.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 28.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 26.4), P(5.4, 25.4), P(6.0, 29.4), P(4.4, 33.4), P(0.3, 34.8)], (1.8, 1.4), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.32)[0]] + [P(*q) for q in loop(7.4, 28.0, 1.3, 1.3, 7)], (1.2, 1.2), 0.9)
    comb = rib(f"Comb{k}", f"Face{k}", [K.along(face, 0.60)[0], P(8.0, 34.4), P(10.4, 37.8)], (1.0, 1.4), 1.5)
    dome = rib(f"Side{k}", None, [P(1.8, 26.4), P(7.0, 22.6), P(14.6, 16.0), P(16.4, 7.0), P(14.0, 1.0), P(17.6, -4.0), P(20.6, -16.0), P(19.4, -30.0), P(12.0, -42.0), P(0.3, -47.6)], (2.3, 2.3), 1.8)          # collar, waist, shell
    limbs += [face, lamp, comb, dome]
    collar = rib(f"Collar{k}", f"Side{k}", [K.along(dome, 0.40)[0], P(8.0, -1.4), P(0.3, -2.4)], (1.5, 1.5), 1.9)
    seam = rib(f"Seam{k}", f"Collar{k}", [K.along(collar, 0.92)[0], P(1.6, -14.0), P(1.6, -30.0), P(1.0, -45.0)], (1.1, 1.0), 2.4)
    limbs += [collar, seam]
    for j, z in enumerate((9.0, -8.0, -19.0, -30.0, -39.0)):
        limbs.append(K.hoop(f"Hoop{k}_{j}", dome, a, z - S, 0.75, (1.2, 1.2), 2.8))
    for j, (r, z) in enumerate(((9.6, -10.0), (12.6, -21.0), (8.0, -31.0))):          # pale spots on the shell
        limbs.append(rib(f"Dimple{k}_{j}", f"Collar{k}" if j == 0 else "Core", ([K.along(collar, 0.5)[0]] if j == 0 else [[0, 0, z - S]]) + [P(*q) for q in loop(r, z, 2.2, 2.8, 7)], (1.1, 1.1), 1.9))
    upper = rib(f"Reach{k}", f"Side{k}", [K.along(dome, 0.17)[0], P(24.0, 17.0), P(38.0, 17.0), P(51.0, 23.0)], (3.0, 3.0), 2.0, sway=FEEL)
    fore = rib(f"Shin{k}", f"Reach{k}", [K.along(upper, 0.98)[0], P(55.0, 32.0), P(52.0, 44.0), P(43.0, 52.0)], (3.2, 2.2), 2.0, sway=FEEL)
    hook = rib(f"Hook{k}", f"Shin{k}", [K.along(fore, 0.98)[0], P(35.0, 55.4), P(28.0, 54.0), P(23.6, 49.0)], (1.9, 0.6), 1.7, sway=FEEL)
    limbs += [upper, fore, hook]
    for i, t in enumerate((0.30, 0.62, 0.94)):          # teeth along the inside
        q = K.along(fore, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Tooth{k}_{i}", f"Shin{k}", [q, P(r0 - 4.4, z0 + 0.6), P(r0 - 7.0, z0 + 3.0)], (1.6, 0.6), 1.6, sway=FEEL))
    for j, (t, pts) in enumerate(((0.46, ((27.0, -2.0), (36.0, -4.0), (42.0, -14.0))), (0.66, ((26.0, -30.0), (34.0, -40.0), (36.0, -54.0))))):
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [K.along(dome, t)[0], *(P(*p) for p in pts)], (2.2, 0.8), 2.0, sway=WALK))
    prisms += K.plates(dome, (0.55, 0.66, 0.77), (0.5, 2.0, 4.4)) + K.plates(upper, (0.30, 0.66), (0.5, 1.9, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 39.6, 5.0))
SKIN = ["Lamp{k}", "Comb{k}", "Collar{k}", "Seam{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Dimple{{k}}_{j}" for j in range(3)] + [f"Tooth{{k}}_{i}" for i in range(3)] + [f"Stride{{k}}_{j}" for j in range(2)]

K.stout_all(["Reach#", "Shin#", "Stride#_#"], limbs, membranes, N, (2.6, 1.7), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the arms arrive first. The rest follows when it is ready.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it only wants a hug. Do not.", grow=[("blade", "Shin{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Hook{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a very small beetle, a very large embrace.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "you are already inside the hug.", grow=[("thread", "Reach{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Cheirotonus",
    "premise": "It was given arms for a much larger beetle and has made it everybody's problem.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 28.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Long-armed chafer (Cheirotonus jansoni)", "kept": ["forelegs longer than the rest of it", "a round shell with a seam and pale spots", "a square collar"],
              "changed": ["no up: two faces the same", "a sting behind the shell"], "vessel": "no hull hugs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Feel ahead, walk after."},
}
