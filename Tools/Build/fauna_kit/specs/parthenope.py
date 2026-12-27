"""The Parthenope: the elbow crab, whose arms are twice as long as the rest of it and folded like a carpenter's rule.

THE REAL ANIMAL (Parthenope longimanus): knobbed all over so that it looks like coral rubble. It opens the long arms slowly and shuts them quickly.
THE HYPERSEA'S: N = 2, seen from above. A small knobbed shield with a pointed brow, two enormous square arms bent hard at the elbow and coming back to the front, tiny claws, short thin legs.

PRISMS: 2 on the shield a side (4) + 4 along each arm (8) + 1 sting = 13.
MOTION (science): the elbows open and close; the legs only keep it off the floor.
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -52.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.3, "pow": 1.4}
FOLD = {"dir": [1, 0, 0.3], "amp": 4.0, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 33.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    shell = rib(f"Side{k}", None, [P(1.6, 31.4), P(5.4, 24.0), P(11.0, 15.0), P(18.0, 7.0), P(23.0, -4.0), P(20.0, -11.0), P(11.0, -17.0), P(0.3, -20.0)], (2.4, 2.1), 1.9)          # a three-cornered shield
    brow = rib(f"Face{k}", None, [P(1.6, 31.4), P(4.4, 33.0), P(2.6, 37.0), P(0.3, 40.6)], (1.8, 1.0), 1.6)          # a pointed brow
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(brow, 0.24)[0]] + [P(*q) for q in loop(6.6, 34.4, 1.3, 1.5, 7)], (1.2, 1.2), 0.9)
    limbs += [shell, brow, lamp]
    for j in range(3):
        limbs.append(K.hoop(f"Hoop{k}_{j}", shell, a, (12.0, 1.0, -9.0)[j] - S, 0.50, (1.2, 1.2), 2.8))
    for j, (r, z) in enumerate(((6.0, 10.0), (12.0, 1.0), (6.0, -7.0))):          # knobs on the shield
        limbs.append(rib(f"Dimple{k}_{j}", "Core", [[0, 0, z - S], P(r - 2.4, z)] + [P(*q) for q in loop(r, z, 2.0, 2.0, 7)], (1.2, 1.2), 1.8))
    upper = rib(f"Reach{k}", f"Side{k}", [K.along(shell, 0.30)[0], P(24.0, 15.0), P(38.0, 10.0), P(53.0, 4.0)], (5.6, 6.0), 2.2, sway=FOLD, normal=[1.0, 0.0, 0.0])          # out to the elbow
    fore = rib(f"Shin{k}", f"Reach{k}", [K.along(upper, 0.98)[0], P(56.0, 10.0), P(50.0, 24.0), P(41.0, 37.0), P(34.0, 46.0)], (6.0, 5.0), 2.2, sway=FOLD, normal=[1.0, 0.0, 0.0])          # and hard back to the front
    limbs += [upper, fore]
    for i, pts in enumerate((((31.0, 55.0), (22.0, 57.0), (17.0, 52.0)), ((27.0, 46.0), (20.0, 47.0), (16.6, 50.0)))):
        limbs.append(rib(f"Claw{k}_{i}", f"Shin{k}", [K.along(fore, 0.98)[0], *(P(*p) for p in pts)], (3.0, 0.8), 1.8, sway=FOLD))
    for host, tag, m in ((upper, "Knob", 4), (fore, "Tooth", 5)):          # square teeth down the outer edge
        for i in range(m):
            q = K.along(host, 0.24 + 0.72 * i / m)[0]
            r0, z0 = K.rz(q)[0], q[2] + S
            d = (0.0, -1.0) if tag == "Knob" else (0.85, 0.5)
            limbs.append(rib(f"{tag}{k}_{i}", host["name"], [q, P(r0 + 3.6 * d[0], z0 + 3.6 * d[1]), P(r0 + 6.0 * d[0], z0 + 6.0 * d[1])], (1.9, 0.7), 1.9, sway=FOLD))
    for j, (t, pts) in enumerate(((0.52, ((28.0, -2.0), (36.0, -6.0), (42.0, -15.0))), (0.66, ((24.0, -14.0), (30.0, -22.0), (33.0, -32.0))), (0.80, ((15.0, -22.0), (19.0, -32.0), (20.0, -42.0))))):
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [K.along(shell, t)[0], *(P(*p) for p in pts)], (1.8, 0.6), 2.1, sway=WALK))
    prisms += K.plates(shell, (0.42, 0.58), (0.5, 2.0, 4.2)) + K.plates(upper, (0.36, 0.72), (0.6, 2.2, 4.8)) + K.plates(fore, (0.22, 0.40), (0.6, 2.2, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
K.stout_all(["Stride#_#", "Shin#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(3)] + [f"Dimple{{k}}_{j}" for j in range(3)] + [f"Knob{{k}}_{i}" for i in range(4)] + [f"Tooth{{k}}_{i}" for i in range(5)] + [f"Stride{{k}}_{j}" for j in range(3)]

K.stout_all(["Reach#", "Claw#_#"], limbs, membranes, N, (2.6, 1.7), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "nothing here but rubble. Rubble with elbows.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it opened slowly. It will not close slowly.", grow=[("blade", "Shin{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Claw{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pile of stones is thinking about lunch.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the elbows are through. Wait for the hands.", grow=[("thread", "Reach{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Parthenope",
    "premise": "Its arms are twice as long as it needs and it has found a use for every inch.",
    "role": "predator",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Elbow crab (Parthenope longimanus)", "kept": ["enormous square arms bent hard at the elbow", "a small knobbed shield with a pointed brow", "short thin legs"],
              "changed": ["no up: two faces the same", "a sting behind the shield"], "vessel": "no hull has elbows"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Open wide, wait, shut."},
}
