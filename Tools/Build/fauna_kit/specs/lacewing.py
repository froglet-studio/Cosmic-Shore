"""Lacewing: a glass-winged drifter of the HyperSea, a tiny bright body between four long netted wings.

THE REAL ANIMAL (Chrysopidae): a tiny slender body, four long narrow glassy wings of nearly one size, round at the tip and netted with fine veins, a bead of
gold sight at each side of the head, and feelers as long as the wings. It flutters weakly and drifts at dusk.
THE HYPERSEA'S: N = 2, seen from above, all four wings open. The veins are the drawing.

PRISMS: 1 on each of four wings (4) + 1 sting = 5.
MOTION (science): front and hind pairs beat half a stroke apart, which is why it looks as if it might not stay up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 25.0
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -LONG]], girth=(1.2, 0.6), design="core", step=2.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.6, 0.12), design="spar", step=2.6)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.4), P(3.0, -3.0), P(3.2, 0.0), P(1.8, 2.6), P(0.3, 3.2)], girth=(0.6, 0.4), design="rib", section=2, step=1.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.74)[0], P(5.4, 6.0), P(12.0, 8.4), P(20.0, 7.0), P(27.0, 3.0)], girth=(0.5, 0.12), design="spar", section=2, step=2.6, sway={"dir": "radial", "amp": 1.0, "waves": 0.6})
    side = K.grown(f"Side{k}", "Core", [P(0.6, -4.0), P(2.6, -7.0), P(2.2, -12.0), P(2.6, -18.0), P(1.6, -LONG + 1.0), P(0.4, -LONG - 2.6)], girth=(0.6, 0.4), design="rib", section=2, step=2.4)
    limbs += [face, feeler, side]
    for s, (z0, lines) in enumerate(((-5.4, (((9.0, -4.0), (21.0, -5.0), (32.0, -9.0), (39.0, -15.6)),
                                              ((9.0, -7.4), (20.0, -11.0), (30.0, -14.8), (38.6, -17.2)),
                                              ((8.0, -11.0), (17.0, -16.4), (27.0, -20.0), (36.4, -18.4)))),
                                     (-10.0, (((7.0, -13.0), (16.0, -20.0), (25.0, -28.6), (29.4, -36.4)),
                                              ((6.4, -15.6), (13.4, -23.8), (21.4, -32.4), (28.0, -38.4)),
                                              ((4.6, -18.6), (9.0, -27.6), (15.6, -36.4), (25.0, -39.6)))))):
        beat = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "phase": math.pi * 0.5 * s}
        names = []
        for j, pts in enumerate(lines):                                                          # front edge, middle vein, rear edge
            names.append(f"Vane{k}_{s}_{j}")
            limbs.append(K.grown(names[-1], "Core", [P(0.6, z0 - 0.9 * j)] + [U(*q) for q in pts], girth=((0.9, 0.4, 0.5)[j], 0.25), design="rib", section=2, step=(2.6, 3.0, 3.0)[j], sway=beat))
        cap = K.grown(f"Cap{k}_{s}", names[0], [K.along(limbs[-3], 1.0)[0], K.along(limbs[-2], 1.0)[0], K.along(limbs[-1], 1.0)[0]], girth=(0.4, 0.4), design="rib", section=2, step=2.0, sway=beat)
        limbs.append(cap)
        edges = [K.find(limbs, n) for n in names]
        for j in (0, 1):                                                                         # the net: a cross vein that runs edge to edge and back
            pts = [K.along(edges[j + i % 2], 0.24 + 0.076 * i)[0] for i in range(10)]
            limbs.append(K.grown(f"Net{k}_{s}_{j}", names[j], pts, girth=(0.4, 0.3), design="rib", section=2, step=2.6, sway=dict(beat, amp=0.5)))
        prisms += K.plates(K.find(limbs, names[0]), (0.66,), (0.5, 1.8, 4.0))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Vane{k}_0_0", f"Vane{k}_0_2", 3, every=2.6))
    membranes.append(K.web(f"Vane{k}_1_0", f"Vane{k}_1_2", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 9.6, 5.0))
VEINS = [f"Vane{{k}}_{s}_{j}" for s in (0, 1) for j in (1, 2)] + ["Cap{k}_0", "Cap{k}_1"] + [f"Net{{k}}_{s}_{j}" for s in (0, 1) for j in (0, 1)]
FORMS = {
    "Time": K.form(limbs, N, "one evening, all of it.", grow=[("stream", "Vane{k}_1_0", 0.97, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "every pane lit.", grow=[("blade", "Side{k}", 0.3, (1.0, 0.0, 0.8), 6.0)], thorns=["Vane{k}_0_0"], bare=["Side{k}"] + VEINS),
    "Mass": K.form(limbs, N, "a window that learned to drift.", grow=[("prop", "Side{k}", 0.3, (1.0, 0.0, 0.8), 4.0)]),
    "Space": K.form(limbs, N, "feelers for the last of the light.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.0), 28.0)]),
}
SPEC = {
    "species": "Lacewing",
    "premise": "A glass-winged drifter grown round its crystal: a tiny bright body between four long netted vanes, "
               "two fine feelers ahead. It is for the shimmer of a dusk swarm seen against the light.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Neuroptera: Chrysopidae (green lacewings)",
              "kept": ["four long narrow netted glassy wings", "a tiny body", "long fine antennae", "a weak shimmering flutter"],
              "changed": ["the wings are always open", "a sting on the body's stub"],
              "vessel": "no hull is a lacewing"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4,
                   "feel": "Light and fluttery: it shimmers and drifts, nimble but never fast."},
}
