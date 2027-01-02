"""The Odontomachus: the trap-jaw ant, which walks about with its jaws locked open in a straight line.

THE REAL ANIMAL (Odontomachus bauri): the jaws shut at sixty metres a second, one of the fastest movements any animal makes. It also snaps them at the ground to throw itself out of trouble.
THE HYPERSEA'S: N = 2, seen from above. A long head, wider in front, with two straight toothed jaws held right out to the sides; a thin waist with one node; six long legs.

PRISMS: 2 on the chest a side (4) + 3 on the back a side (6) + 1 sting = 11.
MOTION (science): the legs run in threes. The jaws do nothing at all, until they do.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 83.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -52.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [1, 0, 0.3], "amp": 4.0, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 14.4), P(5.6, 11.0), P(8.4, 13.0), P(7.6, 18.0), P(10.4, 24.0), P(9.6, 29.0), P(4.0, 31.6), P(0.3, 31.0)], (2.2, 1.9), 1.7)          # a long head, widest in front
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(11.6, 22.6, 1.3, 1.6, 7)], (1.3, 1.3), 0.9)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.86)[0], P(12.0, 32.6), P(24.0, 33.4), P(36.0, 32.4)], (3.4, 2.6), 1.9, normal=[0.0, 0.0, 1.0])          # locked open, straight out
    limbs += [face, lamp, jaw]
    for i, (r, z) in enumerate(((39.0, 37.0), (41.0, 33.0))):          # a fork of teeth at the end
        limbs.append(rib(f"Fang{k}_{i}", f"Jaw{k}", [K.along(jaw, 0.98)[0], P((36.0 + r) / 2 + 0.6, (32.4 + z) / 2), P(r, z)], (1.7, 0.5), 1.4))
    for i in range(3):          # and a row of small ones along it
        q = K.along(jaw, 0.38 + 0.20 * i)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Tooth{k}_{i}", f"Jaw{k}", [q, P(r0 + 0.4, z0 + 1.8), P(r0 + 1.2, z0 + 3.6)], (1.0, 0.4), 1.6))
    limbs.append(rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.70)[0], P(18.0, 25.0), P(28.0, 20.0), P(33.0, 10.0), P(38.0, -2.0)], (1.1, 0.6), 2.4, sway=FEEL))
    chest = rib(f"Chest{k}", None, [P(1.6, 14.4), P(3.0, 7.0), P(7.0, 1.0), P(6.4, -6.0), P(4.4, -14.0), P(3.0, -21.0), P(0.3, -23.0)], (2.1, 1.7), 1.7)
    node = rib(f"Node{k}", "Core", [[0, 0, -24.0 - S], P(3.0, -25.6), P(4.4, -28.6), P(3.0, -31.6), P(0.3, -33.0)], (1.7, 1.3), 1.5)          # one node on the waist
    side = rib(f"Side{k}", "Core", [[0, 0, -34.0 - S], P(5.0, -36.0), P(10.6, -42.0), P(11.4, -50.0), P(8.0, -59.0), P(3.0, -65.0), P(0.3, -67.0)], (2.2, 1.7), 1.8)
    limbs += [chest, node, side]
    for j in range(2):
        limbs.append(K.hoop(f"Hoop{k}_{j}", chest, a, (1.0, -9.0)[j] - S, 0.85, (1.2, 1.2), 2.4))
    for j in range(4):
        limbs.append(K.hoop(f"Band{k}_{j}", side, a, (-40.0, -46.0, -53.0, -60.0)[j] - S, 0.85, (1.3, 1.3), 2.6))
    for j, (t, pts) in enumerate(((0.26, ((18.0, 4.0), (30.0, -4.0), (42.0, 2.0))), (0.46, ((17.0, -10.0), (31.0, -20.0), (44.0, -24.0))), (0.64, ((15.0, -20.0), (27.0, -38.0), (40.0, -58.0))))):
        leg = rib(f"Stride{k}_{j}", f"Chest{k}", [K.along(chest, t)[0], *(P(*p) for p in pts)], (2.4, 0.7), 2.2, sway=RUN)
        limbs.append(leg)
    prisms += K.plates(chest, (0.30, 0.52), (0.5, 1.8, 3.8)) + K.plates(side, (0.34, 0.52, 0.70), (0.5, 1.9, 4.2))
membranes += [K.web("Face0", "Face1", 2), K.web("Chest0", "Chest1", 2), K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 12.6, 5.0))
K.stout_all(["Stride#_#", "Feeler#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Node{k}", "Feeler{k}"] + [f"Tooth{{k}}_{i}" for i in range(3)] + [f"Hoop{{k}}_{j}" for j in range(2)] + [f"Band{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "it has been about to do this all day.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "click.", grow=[("blade", "Jaw{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Fang{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the hinge is most of the ant.", grow=[("prop", "Face{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "too late.", grow=[("thread", "Jaw{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Odontomachus",
    "premise": "It keeps its mouth open all day, and nobody has ever asked it to close it.",
    "role": "predator",
    "symmetry": N,
    "lead": 23.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trap-jaw ant (Odontomachus bauri)", "kept": ["two straight jaws locked open right out to the sides", "a long head widest in front", "one node on a thin waist"],
              "changed": ["no up: two faces the same", "the sting is the ant's own"], "vessel": "no hull carries a sprung trap"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Run at it. Let the jaws decide."},
}
