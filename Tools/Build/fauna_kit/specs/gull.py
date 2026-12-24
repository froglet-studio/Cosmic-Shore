"""Gull: the wheeling flock-bird of the murmurations: a long narrow span kinked at the elbow into an M, dark barred tips, a stout white body and a hooked bill.

THE REAL ANIMAL: a stout smooth body, a strong bill with a hook at its end, a clean square fan of a tail, and long narrow pointed wings, white behind and black at the tip.
THE HYPERSEA'S: N = 2, seen from above. The Albatross is a straight plank; this one is bent, and its tail is a wide fan. (Until 2026-12-24 it was two vanes and a rod.)

PRISMS: 3 on each side + 1 sting = 7, the count and sizes it always had.
MOTION: a lazy beat from the elbow out, then a long hang on the wind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 25.0
BEAT = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.35, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.4, 0.7), design="core", step=2.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.0]], girth=(0.4, 0.12), design="spar", step=2.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.14, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.6, -3.0), P(3.0, -3.0), P(3.6, -0.4), P(3.0, 2.2), P(1.5, 3.6), P(1.4, 6.4), P(1.1, 7.8), P(0.2, 8.6)], girth=(0.8, 0.5), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -2.6), P(3.8, -5.0), P(5.0, -10.0), P(4.2, -17.0), P(2.2, -LONG + 0.4)], girth=(0.9, 0.5), design="rib", section=2, step=2.2)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -5.0), U(8.0, -1.0), U(16.0, 2.0), U(20.0, 1.4), U(28.0, -5.0), U(37.0, -14.0), U(44.0, -23.0)], girth=(1.3, 0.3), design="rib", section=2, step=2.4, sway=BEAT)
    rear = K.grown(f"Strake{k}", "Core", [P(0.6, -14.0), U(8.0, -13.0), U(15.0, -8.6), U(20.0, -8.0), U(28.0, -13.0), U(36.0, -18.6), U(44.0, -23.0)], girth=(0.8, 0.3), design="rib", section=2, step=2.6, sway=BEAT)
    limbs += [face, side, lead, rear]
    membranes.append(K.web(lead, rear, 5))
    for j, t in enumerate((0.76, 0.83, 0.90)):                                                       # the dark bars of the tip
        p, q = K.along(lead, t)[0], K.along(rear, t)[0]
        limbs.append(K.grown(f"Bar{k}_{j}", f"Pinion{k}", [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(1.7, 1.5), design="rib", section=2, step=1.8, sway=BEAT))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 3.0), P(2.8, -LONG), P(5.6, -LONG - 6.0), P(7.2, -LONG - 11.0), P(3.6, -LONG - 11.8), P(0.4, -LONG - 11.4)], girth=(0.7, 0.4), design="rib", section=2, step=2.2)
    limbs.append(fan)
    prisms += K.plates(lead, (0.62,), (0.5, 1.4, 3.0)) + K.plates(rear, (0.30, 0.56), (0.5, 1.4, 3.0))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 4), K.web("Fan0", "Fan1", 4)]
prisms.append(K.sting(tail, -LONG - 10.4, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}"]
FORMS = {
    "Time": K.form(limbs, N, "already turning.", grow=[("stream", "Pinion{k}", 0.97, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "it wants what you have.", grow=[("blade", "Pinion{k}", 0.42, (0.4, 0.0, 1.0), 8.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the great black-backed one.", grow=[("prop", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "hung on the wind, a long way out.", grow=[("thread", "Strake{k}", 0.90, (0.3, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Gull",
    "premise": "The bent M-wing of the wheeling flocks: it hangs on the wind and circles, kinked at the elbow. The feeling "
               "is ease: loose, lazy, always turning.",
    "role": "omnivore",
    "symmetry": N,
    "sway_hz": 0.5,
    "lead": 8.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "gulls, terns, kittiwakes", "kept": ["the elbow-kinked M wing", "a square tail fan, a hooked bill", "wheeling glides"],
              "changed": ["three dark bars at each tip", "two identical faces, no up"],
              "vessel": "no hull is a gull"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "Loose and wheeling: it turns tight and easily, circling where others go straight."},
}
