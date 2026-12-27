"""The Centipede: one long rope of limbs, and two hooks.

THE REAL ANIMAL (Scolopendra): a flat round head with long feelers and two curved venom hooks beneath it, a ribbon of a body in many equal
segments, one pair of limbs to each, every limb swept back a little more than the one before, and a last pair that trails behind like a second pair of feelers.
THE HYPERSEA'S: N = 2, seen from above, and it flies as it runs: the wave goes down the limbs, not down the body.

PRISMS: 8 down the core + 1 on each hook (2) + 2 on limbs of each side (4) + 1 on each trailing limb (2) + 1 sting = 17.
MOTION (science): the metachronal wave: each limb a little after the one ahead, and the rope swings slowly side to side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SEGMENTS = 2, 104.0, 12
FLEX = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.9, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(1.8, 1.0), design="core", step=4.4, sway=FLEX)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.15), design="spar", step=4.4, sway=FLEX)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(7.4, -7.0), P(9.4, -1.0), P(6.6, 5.0), P(0.4, 8.0)], girth=(1.1, 0.7), design="rib", section=2, step=2.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.74)[0], P(9.0, 14.0), P(17.0, 21.0), P(28.0, 20.0), P(38.0, 11.0)], girth=(1.2, 0.2), design="spar", section=2, step=3.6, sway={"dir": "radial", "amp": 2.4, "waves": 0.5})
    hook = K.grown(f"Hook{k}", "Core", [P(0.8, -9.0), U(9.0, -11.0), U(15.0, -6.0), U(14.4, 2.0), U(8.0, 8.4)], girth=(3.2, 0.2), design="spar", section=2, step=2.8)
    limbs += [face, feeler, hook]
    prisms += K.plates(hook, (0.30,), (0.6, 2.4, 3.8))
    edge = [P(0.8, -6.0)]                                                                        # the edge of the rope: one line, notched at every segment
    for j in range(SEGMENTS):
        z, w = -9.0 - 7.7 * j, 7.4 - 0.16 * j
        edge += [P(w, z - 1.0), P(w + 0.5, z - 5.4), P(w - 2.6, z - 7.0)]
    edge.append(P(0.8, -LONG + 0.6))
    side = K.grown(f"Side{k}", None, [P(1.6, -2.4)] + edge, girth=(0.9, 0.6), design="rib", section=2, step=4.4, sway=FLEX)
    limbs.append(side)
    for j in range(SEGMENTS):
        z, back = -13.6 - 7.7 * j, 1.2 * j
        r = 25.0 + 2.0 * math.sin(math.pi * j / (SEGMENTS - 1)) + 0.3 * j
        limbs.append(K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z), U(10.0, z + 1.4 - 0.3 * back), U(12.0, z + 1.2 - 0.4 * back), U(r - 5.0, z - 3.0 - back), U(r, z - 9.0 - back)], girth=(1.5, 0.15), design="spar", section=2, step=5.0,
                             sway={"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "phase": -1.05 * j}))
        if j in (3, 8):
            prisms += K.plates(limbs[-1], (0.56,), (0.6, 1.8, 4.6))
    trail = K.grown(f"Trail{k}", "Core", [P(0.8, -LONG + 2.0), P(7.0, -LONG - 5.0), P(14.0, -LONG - 18.0), P(16.0, -LONG - 31.0), P(12.0, -LONG - 41.0)], girth=(2.0, 0.2), design="spar", section=2, step=3.6, sway=FLEX)
    limbs.append(trail)
    prisms += K.plates(trail, (0.42,), (0.6, 2.2, 5.0))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3)]
prisms += K.plates(core, tuple(0.14 + 0.112 * j for j in range(8)), (0.7, 5.2, 5.6))
prisms.append(K.sting(pith, -LONG - 23.6, 6.0))
STRIDES = [f"Stride{{k}}_{j}" for j in range(SEGMENTS)]
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.8, 1.0), every=6.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "the whole wave at once.", grow=[("stream", "Trail{k}", 0.96, (0.4, 0.0, -1.0), 44.0)]),
    "Charge": K.form(limbs, N, "do not pick it up.", grow=[("blade", "Hook{k}", 0.4, (1.0, 0.2, 0.2), 12.0)], thorns=["Hook{k}"], bare=["Side{k}"] + STRIDES),
    "Mass": K.form(limbs, N, "the one that lives under the hill.", grow=[("prop", "Trail{k}", 0.4, (1.0, 0.0, -0.3), 9.0)], bare=STRIDES),
    "Space": K.form(limbs, N, "feelers for the next cave.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.0), 46.0)]),
}
SPEC = {
    "species": "Centipede",
    "premise": "One long rope of limbs and two hooks. The wave runs down it and never seems to reach the end.",
    "role": "predator", "symmetry": N, "lead": 22.0, "sway_hz": 0.9, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Scolopendra (the giant centipedes)", "kept": ["one pair of limbs to a segment", "venom hooks under the head", "long feelers", "a trailing last pair"],
              "changed": ["twelve segments, not twenty one"], "vessel": "no hull has a row of limbs"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 6.0, "feel": "Pour yourself round corners. Bite last."},
}
