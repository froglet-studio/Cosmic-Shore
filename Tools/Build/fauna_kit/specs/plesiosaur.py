"""The Plesiosaur: a very long neck with four wings behind it.

THE REAL ANIMAL (Plesiosauria): a tiny head on a neck as long as everything else, a broad flat body like a turtle's without its shell, four long narrow
flippers of nearly one size, and a short tail.
THE HYPERSEA'S: N = 2, seen from above. The heart is held in the throat, and the whole animal follows it.

PRISMS: 5 down the core + 2 on each front oar (4) + 2 on each back oar (4) + 1 on each flank (2) + 1 sting = 16.
MOTION (science): it flies under water with four wings: the back pair beats half a stroke after the front pair, in the push the front pair leaves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, NECK, LONG = 2, 50.0, 100.0
FLEX = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.35, "pow": 1.2}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(2.0, 1.4), design="core", step=4.0, sway=FLEX)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(1.4, 0.2), design="spar", step=4.0, sway=FLEX)
limbs, membranes, prisms = [], [], []
OUT = [(1.2, -2.6), (3.6, -7.0), (3.4, -20.0), (4.0, -36.0), (6.4, -46.0), (14.0, -54.0), (18.0, -66.0), (16.0, -82.0), (8.0, -95.0), (4.0, -106.0), (1.0, -LONG - 20.0)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(4.8, -4.0), P(5.6, 1.0), P(4.0, 7.0), P(2.2, 12.6), P(0.4, 14.4)], girth=(1.0, 0.6), design="rib", section=2, step=2.8)
    side = K.grown(f"Side{k}", None, [P(*q) for q in OUT], girth=(1.2, 0.5), design="rib", section=2, step=3.6, sway=FLEX)
    dome = K.grown(f"Dome{k}", "Core", [Q(0.8, -NECK + 8.0), Q(8.0, -NECK - 6.0), Q(10.0, -NECK - 22.0), Q(6.0, -NECK - 38.0), Q(0.8, -LONG + 0.6)], girth=(0.9, 0.6), design="rib", section=2, step=4.0, sway=FLEX)
    limbs += [face, side, dome]
    for j in range(3):                                                                           # hoops round the body, half to a side
        z, r = -58.0 - 12.0 * j, (16.0, 18.0, 15.0)[j]
        limbs.append(K.grown(f"Hoop{k}_{j}", "Core", [Q(0.8, z), Q(9.6, z), K.polar(0.62 * r, a + math.pi / 4, z), P(r, z), K.polar(0.62 * r, a - math.pi / 4, z), Q(-9.6, z)], girth=(0.7, 0.7), design="rib", section=2, step=4.6))
    prisms += K.plates(side, (0.62,), (0.6, 3.0, 6.0))
    for j, (z0, reach, back) in enumerate(((-55.0, 54.0, 30.0), (-85.0, 47.0, 30.0))):
        beat = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.25, "phase": math.pi * j}
        root = 15.0 if j == 0 else 13.0
        tip = U(root + 0.80 * reach, z0 - back - 8.0)
        lead = K.grown(f"Oar{k}_{j}", "Core", [P(0.8, z0), P(root, z0 - 1.0), U(root + 0.36 * reach, z0 - 0.20 * back), U(root + 0.66 * reach, z0 - 0.62 * back), tip], girth=(2.0, 0.4), design="rib", section=2, step=4.2, sway=beat)
        trail = K.grown(f"Edge{k}_{j}", "Core", [P(0.8, z0 - 8.0), P(root - 1.0, z0 - 13.0), U(root + 0.24 * reach, z0 - 0.52 * back - 6.0), U(root + 0.52 * reach, z0 - 0.92 * back - 5.0), tip], girth=(0.9, 0.3), design="rib", section=2, step=5.0, sway=beat)
        limbs += [lead, trail]
        membranes.append(K.web(lead, trail, 3))
        prisms += K.plates(lead, (0.42, 0.68), (0.6, 3.0, 6.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3)]
prisms += K.plates(core, (0.16, 0.32, 0.50, 0.66, 0.82), (0.7, 4.0, 7.0))
prisms.append(K.sting(pith, -LONG - 33.6, 7.0))
FORMS = {
    "Time": K.form(limbs, N, "four wings, one stroke.", grow=[("stream", "Oar{k}_1", 0.97, (0.5, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "the neck goes first.", grow=[("blade", "Side{k}", 0.62, (1.0, 0.0, -0.4), 12.0)], thorns=["Oar{k}_0"], bare=["Dome{k}", "Edge{k}_0", "Edge{k}_1", "Hoop{k}_0", "Hoop{k}_1", "Hoop{k}_2"]),
    "Mass": K.form(limbs, N, "an island with a neck.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.4), 9.0)], bare=["Dome{k}"]),
    "Space": K.form(limbs, N, "all reach.", grow=[("thread", "Oar{k}_1", 0.97, (0.6, 0.0, -1.0), 48.0)]),
}
SPEC = {
    "species": "Plesiosaur",
    "premise": "A very long neck with four wings behind it. The front of it arrives well before the rest.",
    "role": "predator", "symmetry": N, "lead": 15.0, "sway_hz": 0.45, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Plesiosauria (the long-necked plesiosaurs)", "kept": ["a tiny head on a very long neck", "four long flippers of nearly one size", "a broad flat body", "a short tail"],
              "changed": ["the sting on the tail"], "vessel": "no hull has a neck"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.0, "feel": "Point the neck and wait for the rest of you."},
}
