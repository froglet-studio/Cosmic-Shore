"""The Triturus: a great crested newt, an ordinary brown newt that comes out in spring as a dragon.

THE REAL ANIMAL (Triturus cristatus): for most of the year he lives under a log and looks like a wet stick. In spring he goes back to the pond and grows a crest, tall and jagged from the neck to the hips, with a gap, and then a second one along the tail with a white stripe down it. He dances in front of her with it. If a newt loses a leg it grows another, bones and all, and again if it has to.
THE HYPERSEA'S: N = 2. In one plane, the crest: a row of tall ragged points, a gap at the hips, and a deep blade of a tail. In the other, a flat round head, a soft body and four thin legs with long spread fingers.

PRISMS: 4 up each side of the crest and tail (8) + 1 on each leg (4) + 1 sting = 13.
MOTION (science): the tail does the swimming. The legs hang. The crest is for show, and it shows.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 166.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -130.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.2, "pow": 1.2}
WAVE = {"dir": [0, 1, 0], "amp": 13.0, "waves": 1.0, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    spine = rib(f"Side{k}", None, [P(1.8, 28.4), P(6.0, 20.0), P(8.0, 0.0), P(8.0, -24.0), P(6.0, -46.0), P(4.0, -80.0), P(0.8, -126.0)], (2.0, 1.4), 7.0, sway=WAVE)
    limbs.append(spine)
    saw = [(22.0, 12.0), (11.0, 3.0), (30.0, -2.0), (12.0, -13.0), (30.0, -18.0), (11.0, -29.0), (21.0, -35.0)]          # tall and ragged: a point, a dip, a point
    for i, q in enumerate(saw):
        s0 = K.along(spine, 0.09 + 0.054 * i)[0]
        limbs.append(rib(f"Quill{k}_{i}", f"Side{k}", [s0, P(*q)], (2.2, 0.8), 8.0))
    crest = [f"Quill{k}_{j}" for j in range(len(saw))]
    for m, n in zip(crest, crest[1:]):
        membranes.append(K.web(m, n, 2))
    for j in (2, 4):
        prisms += K.plates(next(l for l in limbs if l["name"] == crest[j]), (0.72,), (0.5, 1.7, 4.0))
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(spine, 0.47)[0], P(15.0, -58.0), P(20.0, -72.0), P(20.0, -90.0), P(14.0, -110.0), P(1.0, -132.0)], (2.4, 1.0), 4.4, sway=dict(WAVE, amp=6.0))          # the second crest, all tail
    limbs.append(fin)
    prisms += K.plates(fin, (0.36, 0.62), (0.5, 2.0, 5.0))
    root = rib(f"Root{k}", f"Side{k}", [K.along(spine, x)[0] for x in (0.48, 0.62, 0.8, 0.97)], (1.0, 1.0), 14.0, sway=dict(WAVE, amp=6.0))
    limbs.append(root)
    membranes.append(K.web(root, fin, 2))
    face = rib(f"Face{k}", None, [Q(1.8, 28.4), Q(9.0, 27.0), Q(13.0, 34.0), Q(12.6, 43.0), Q(8.0, 51.0), Q(0.6, 55.0)], (2.4, 1.6), 3.0)          # flat, round, pleased
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.5)[0]] + [Q(*q) for q in loop(8.0, 41.0, 2.4, 2.6, 8)], (1.6, 1.6), 1.8))
    flank = rib(f"Flank{k}", None, [Q(1.8, 28.4), Q(6.6, 24.0), Q(9.6, 14.0), Q(13.0, -8.0), Q(12.0, -30.0), Q(7.0, -46.0), Q(3.0, -72.0), Q(0.8, -110.0)], (2.4, 1.6), 6.4)
    limbs.append(flank)
    for name, t, pts, cl, ph in (("Fore", 0.12, ((21.0, 20.0), (29.0, 28.0)), ((36.0, 41.0), (43.0, 35.0), (45.0, 25.0)), 0.0), ("Hind", 0.44, ((23.0, -44.0), (32.0, -37.0)), ((43.0, -30.0), (47.0, -41.0), (42.0, -51.0)), 3.1)):
        limb = rib(f"{name}{k}", f"Flank{k}", [K.along(flank, t)[0]] + [Q(*q) for q in pts], (3.0, 2.4), 3.8, sway=dict(RUN, phase=ph + (math.pi if k else 0.0)))
        limbs.append(limb)
        prisms += K.plates(limb, (0.55,), (0.5, 1.7, 3.6))
        w = K.along(limb, 0.97)[0]
        limbs += [rib(f"{name}Toe{k}_{i}", f"{name}{k}", [w, Q(*q)], (1.7, 0.6), 5.4, sway=dict(RUN, phase=ph + (math.pi if k else 0.0))) for i, q in enumerate(cl)]
membranes += [K.web("Face0", "Face1", 2), K.web("Flank0", "Flank1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Root{k}"] + [f"Quill{{k}}_{i}" for i in range(7)] + [f"{n}Toe{{k}}_{i}" for n in ("Fore", "Hind") for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it dances first.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "in spring the stick gets up, and it has points on.", grow=[("blade", "Hind{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "take a leg. It will grow another, bones and all.", grow=[("prop", "Flank{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "tall, ragged, and only for the season.", grow=[("thread", "Fin{k}", 0.5, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Triturus",
    "premise": "An ordinary brown newt that comes out in spring as a dragon.",
    "role": "predator",
    "symmetry": N,
    "lead": 41.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Great crested newt (Triturus cristatus)", "kept": ["a tall jagged crest with a gap at the hips", "a second crest along a deep tail", "a flat round head and four thin legs with long fingers"],
              "changed": ["the crest stands below as well as above, because there is no up", "a sting at the end of the tail"], "vessel": "no hull grows a crest in spring"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 17.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "The tail does the work. The crest is for show."},
}
