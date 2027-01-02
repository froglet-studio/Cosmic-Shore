"""The Henodus: a table that eats.

THE REAL ANIMAL (Henodus chelyops): not a turtle. It came to the same answer by another road, in a salt lagoon in Germany when dinosaurs were new: a shell twice as wide as it needed to be, made of hundreds of small tiles, and a head cut off square in front like a spade. It scraped weed off the bottom with the straight edge and strained it through a fringe.
THE HYPERSEA'S: N = 2. In one plane, a shell far wider than it is long, tiled in rows, with a corner at each shoulder and hip, a square-ended head like a spade, four small paddling feet and a short thin tail. In the other, how flat it is.

PRISMS: 4 round the edge of each side of the shell (8) + 1 on each hind foot (2) + 1 sting = 11.
MOTION (science): scrape. Strain. Scrape.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 130.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -78.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

PAD = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: hardly anything
    edge = rib(f"Side{k}", None, [P(1.8, 24.4), P(10.0, 20.0), P(24.0, 18.0), P(40.0, 24.0), P(53.0, 14.0), P(57.0, -4.0), P(54.0, -24.0), P(42.0, -38.0), P(26.0, -36.0), P(10.0, -40.0), P(1.0, -40.0)], (3.4, 2.4), 3.0)          # wider than it is long
    limbs.append(edge)
    prisms += K.plates(edge, (0.30, 0.42, 0.54, 0.66), (0.5, 2.1, 5.2))
    for j, (t, u) in enumerate(((0.24, 0.80), (0.12, 0.885))):          # rows of tiles, one way
        p0, p1 = K.along(edge, t)[0], K.along(edge, u)[0]
        r0, r1 = K.rz(p0)[0], K.rz(p1)[0]
        limbs.append(rib(f"Row{k}_{j}", f"Side{k}", [p0, P(0.5 * (r0 + r1) + 2.0, -8.0), p1], (2.2, 2.0), 3.2))
    for j, (t, z) in enumerate(((0.405, 9.0), (0.485, -6.0), (0.57, -21.0))):          # and the other
        q = K.along(edge, t)[0]
        limbs.append(rib(f"Course{k}_{j}", f"Side{k}", [q, P(28.0, z), P(2.0, z)], (2.2, 2.0), 3.2))
    face = rib(f"Face{k}", None, [P(1.8, 24.4), P(7.0, 27.0), P(9.0, 36.0), P(12.0, 46.0), P(17.0, 55.0), P(17.0, 60.0), P(0.4, 60.0)], (2.8, 2.6), 2.4)          # a spade, cut off square
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(8.0, 45.0, 1.8, 2.0, 8)], (1.7, 1.7), 1.2))
    for name, t, pts, ph in (("Fore", 0.24, ((44.0, 36.0), (56.0, 42.0)), 0.0), ("Hind", 0.72, ((48.0, -50.0), (57.0, -60.0)), 3.1)):
        leg = rib(f"{name}{k}", f"Side{k}", [K.along(edge, t)[0]] + [P(*q) for q in pts], (4.4, 3.0), 3.0, sway=dict(PAD, phase=ph + 3.1 * k))
        limbs.append(leg)
        w = K.along(leg, 0.96)[0]
        r0, z0, s = K.rz(w)[0], w[2] + S, (1.0 if name == "Fore" else -1.0)
        toes = [rib(f"{name}Toe{k}_{j}", f"{name}{k}", [w, P(r0 + dr, z0 + s * dz)], (1.8, 0.7), 2.8, sway=dict(PAD, phase=ph + 3.1 * k)) for j, (dr, dz) in enumerate(((3.0, 10.0), (8.6, 6.0), (10.0, -1.0)))]
        limbs += toes
        if name == "Hind":
            prisms += K.plates(leg, (0.55,), (0.5, 1.7, 4.2))
    limbs.append(rib(f"Case{k}", None, [Q(1.8, 24.4), Q(7.0, 12.0), Q(9.0, -8.0), Q(6.0, -30.0), Q(1.0, -40.0)], (2.4, 1.7), 4.0))
membranes += [K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Fore{k}", "Row{k}_0", "Row{k}_1"] + [f"Course{{k}}_{j}" for j in range(3)] + [f"{n}Toe{{k}}_{j}" for n in ("Fore", "Hind") for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "scrape.", grow=[("stream", "ForeToe{k}_1", 0.95, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it is not a turtle, and the corners are sharp.", grow=[("blade", "ForeToe{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["HindToe{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a table that eats.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "twice as wide as it needed to be.", grow=[("thread", "ForeToe{k}_1", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Henodus",
    "premise": "A table that eats.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 38.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Henodus chelyops", "kept": ["a tiled shell far wider than it is long", "a head cut off square like a spade", "small paddling feet and a thin tail"],
              "changed": ["it is the same above and below, because there is no up", "a sting behind the table"], "vessel": "no hull is wider than it is long"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Scrape. Strain. Scrape."},
}
K.solid(SPEC)          # drawn flat, then given its thickness
SPEC["membranes"].append(K.web("Side0", "Side1", 4, every=2.6))          # the whole shell is solid (view.py --in-game); after its hoops, which sit on the head
