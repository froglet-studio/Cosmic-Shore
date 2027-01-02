"""The Stag Beetle: a small knight carrying its own antlers.

THE REAL ANIMAL (Lucanus cervus): jaws as long as the rest of the front half, curved like antlers, with a fork at the tip and one tooth half way; a broad
square head, a wide neck plate, two smooth wing cases that meet in a line, and six hooked limbs.
THE HYPERSEA'S: N = 2, seen from above. The heart rides between the jaws, and the head follows it.

PRISMS: 4 down the core + 2 on each wing case (4) + 1 on each neck plate (2) + 1 on each of six limbs (6) + 1 sting = 17.
MOTION (science): the jaws open and close slowly; the limbs step in threes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SET = 2, 85.0, 15.0                                                                    # SET: how far the body hangs back, so the heart rides between the jaws
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.8, 0.8), design="core", step=3.4)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.15), design="spar", step=4.0)
limbs, membranes, prisms = [], [], []
GAPE = {"dir": "radial", "amp": 1.8, "waves": 0.1}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - SET)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - SET)
    U = lambda r, z, h=0.2, a=a: K.lifted(r, a, z - SET, h * r)
    face = K.grown(f"Face{k}", "Core", [P(0.8, -2.8), P(0.8, -10.0), P(14.0, -10.0), P(16.4, -7.0), P(15.0, 0.6), P(0.4, 3.0)], girth=(1.1, 0.8), design="rib", section=2, step=3.0)
    outer = K.grown(f"Jaw{k}", f"Face{k}", [K.along(face, 0.66)[0], P(18.6, 7.0), P(21.0, 16.0), P(18.6, 26.0), P(12.4, 33.0), P(5.0, 37.0)], girth=(1.3, 0.3), design="spar", section=2, step=3.2, sway=GAPE)
    inner = K.grown(f"Inner{k}", f"Face{k}", [K.along(face, 0.82)[0], P(11.4, 7.0), P(13.6, 13.0), P(7.0, 18.0), P(14.0, 20.6), P(12.6, 27.0), P(5.0, 37.0)], girth=(0.9, 0.3), design="spar", section=2, step=3.2, sway=GAPE)
    fork = K.grown(f"Fork{k}", f"Jaw{k}", [K.along(outer, 0.78)[0], P(14.8, 39.4)], girth=(3.4, 0.2), design="spar", section=2, step=2.8, sway=GAPE)
    limbs += [face, outer, inner, fork]
    membranes.append(K.web(outer, inner, 3))
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.60)[0], P(23.0, -1.0), P(24.0, -0.4), P(30.0, 7.0), P(35.0, 8.6)], girth=(1.0, 0.8), design="spar", section=2, step=3.2)
    plate = K.grown(f"Plate{k}", "Core", [P(0.8, -2.8), P(0.8, -12.0), P(15.0, -12.0), P(18.6, -17.0), P(16.4, -24.0), P(0.8, -25.4)], girth=(1.1, 0.8), design="rib", section=2, step=3.2)
    case = K.grown(f"Case{k}", "Core", [P(0.8, -26.6), P(16.4, -27.4), P(20.0, -36.0), P(19.4, -52.0), P(13.0, -67.0), P(1.2, SET - LONG - 4.0)], girth=(1.2, 0.8), design="rib", section=2, step=3.4)
    seam = K.grown(f"Seam{k}", "Core", [P(0.8, -26.6), P(1.2, -34.0), P(1.2, -50.0), P(1.2, -62.0), P(1.2, SET - LONG - 4.0)], girth=(0.7, 0.5), design="rib", section=2, step=4.4)
    dome = K.grown(f"Dome{k}", "Core", [Q(0.8, -11.0), Q(8.0, -18.0), Q(7.0, -26.0), Q(10.0, -40.0), Q(8.0, -58.0), Q(0.8, SET - LONG + 0.4)], girth=(0.8, 0.5), design="rib", section=2, step=4.4)
    limbs += [feeler, plate, case, seam, dome]
    membranes += [K.web(case, seam, 3)]
    prisms += K.plates(case, (0.40, 0.62), (0.6, 2.8, 5.6)) + K.plates(plate, (0.60,), (0.6, 2.8, 5.0))
    for j, (z0, pts) in enumerate(((-18.0, ((22.0, -14.0), (32.0, -7.0), (33.0, -6.0), (37.0, 5.0), (43.0, 11.0))),
                                   (-34.0, ((24.0, -36.0), (35.0, -36.0), (36.4, -37.0), (43.0, -47.0), (50.0, -50.0))),
                                   (-46.0, ((23.0, -53.0), (32.0, -61.0), (33.0, -63.0), (34.0, -77.0), (40.0, -85.0))))):
        limbs.append(K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z0)] + [U(*q) for q in pts], girth=(1.9, 0.3), design="spar", section=2, step=3.8, sway={"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "phase": math.pi * (j + k)}))
        prisms += K.plates(limbs[-1], (0.50,), (0.6, 2.0, 4.8))
membranes += [K.web("Face0", "Face1", 3), K.web("Plate0", "Plate1", 3)]
prisms += K.plates(core, (0.36, 0.54, 0.70, 0.85), (0.7, 4.2, 5.2))
prisms.append(K.sting(pith, -LONG - 19.6, 6.0))

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a charge: ribbons off the heels.", grow=[("stream", "Stride{k}_2", 0.97, (0.6, 0.0, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "the duel.", grow=[("blade", "Plate{k}", 0.55, (1.0, 0.3, 0.2), 13.0)], thorns=["Jaw{k}"], bare=["Dome{k}", "Seam{k}", "Face{k}"]),
    "Mass": K.form(limbs, N, "a gate that walks.", grow=[("prop", "Plate{k}", 0.55, (1.0, 0.0, 0.2), 9.0)], bare=["Dome{k}", "Seam{k}"]),
    "Space": K.form(limbs, N, "a very tall helmet.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.4), 44.0)]),
}
SPEC = {
    "species": "StagBeetle",
    "premise": "A small knight carrying its own antlers. It has only ever fought other small knights.",
    "role": "herbivore", "symmetry": N, "lead": 26.0, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Lucanus cervus (the stag beetle)", "kept": ["jaws like antlers, forked, with one tooth", "a square head and a neck plate", "two smooth cases that meet in a line", "six hooked limbs"],
              "changed": ["domed on both faces"], "vessel": "no hull has jaws this long"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 60.0, "attack": "whip", "turn_rate": 4.0, "feel": "Lower the antlers and walk forward."},
}
