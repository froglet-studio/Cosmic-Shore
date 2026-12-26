"""Egret (heron-like): the long, slow wader of the murmurations: a dagger bill, a neck folded into a bulge, broad bowed wings and two long legs trailing far behind.

THE REAL ANIMAL: in flight an egret folds its neck back, so the breast makes a deep keel under a dagger of a bill; the wings are broad and strongly bowed; the thin black legs
trail straight out behind; fine plumes stream from its back.
THE HYPERSEA'S: N = 2, seen from above. The Crane flies with its neck stretched out and has open fingers; this one is tucked, bow-winged and smooth-edged. (Until 2026-12-24 it
had moth's wings and a separate bow for a neck.)

PRISMS: 2 on each side + a sting on each trailing shank = 6, the count it always had.
MOTION: slow deep beats; the shanks lag a little behind every turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
BEAT = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.3, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.3, 0.6), design="core", step=2.6)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Dagger{k}", None, [P(0.6, -3.2), P(2.2, -3.0), P(2.6, -0.4), P(2.0, 2.4), P(1.0, 4.4), P(0.7, 9.0), P(0.15, 14.4)], girth=(0.8, 0.35), design="rib", section=2, step=1.8)
    neck = K.grown(f"Fold{k}", "Core", [P(0.6, -2.6), P(2.0, -4.0), P(1.7, -6.4), P(5.4, -7.6), P(7.0, -11.0), P(5.6, -15.0), P(3.6, -22.0), P(1.8, -LONG + 0.4)], girth=(0.9, 0.5), design="rib", section=2, step=1.9)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -9.6), U(9.0, -6.0), U(19.0, -4.4), U(29.0, -8.0), U(37.0, -15.6), U(41.0, -25.0)], girth=(1.2, 0.5), design="rib", section=2, step=2.6, sway=BEAT)
    hem = [P(0.6, -21.6)]
    for j in range(6):                                                                               # long soft feathers along the hem
        r = 7.0 + 5.4 * j
        hem += [U(r, -25.4 - 0.1 * j * j), U(r + 3.6, -22.6 - 0.12 * j * j)]
    rear = K.grown(f"Strake{k}", "Core", hem + [U(41.0, -25.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.4, sway=BEAT)
    fan = K.grown(f"Fan{k}", "Core", [P(0.5, -LONG + 4.0), P(2.6, -LONG + 1.0), P(3.8, -LONG - 5.0), P(0.4, -LONG - 7.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.2)
    shank = K.grown(f"Shank{k}", "Core", [P(0.6, -LONG + 1.0), P(2.2, -LONG - 8.0), P(3.0, -LONG - 18.0), P(4.6, -LONG - 30.0)], girth=(1.1, 0.5), design="spar", section=2, step=2.8, sway={"dir": [1, 0, 0], "amp": 1.6, "waves": 0.4})
    limbs += [face, neck, lead, rear, fan, shank]
    membranes += [K.web(lead, rear, 5)]
    prisms += K.plates(lead, (0.62,), (0.5, 1.6, 3.0)) + K.plates(rear, (0.60,), (0.5, 1.6, 3.0))
    prisms.append({"name": f"Sting{k}", "spindle": f"Shank{k}", "kind": "danger", "role": "stinger", "at": P(4.8, -LONG - 31.8), "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})
membranes += [K.web("Dagger0", "Dagger1", 2), K.web("Fold0", "Fold1", 4), K.web("Fan0", "Fan1", 3)]
SKIN = ["Strake{k}", "Fold{k}", "Fan{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one beat, and the whole lake has gone by.", grow=[("stream", "Pinion{k}", 0.97, (0.2, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the dagger was always the point.", grow=[("blade", "Pinion{k}", 0.55, (0.3, 0.0, 1.0), 8.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands in the air as it stands in the water.", grow=[("prop", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 9.0)]),
    "Space": K.form(limbs, N, "the plumes it grows for no one to see.", grow=[("thread", "Strake{k}", 0.50, (0.15, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Egret",
    "premise": "The long one: a dagger ahead, a folded neck, slow great wings and legs trailing far behind. The feeling "
               "is patience in motion.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.35,
    "lead": 14.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "herons, egrets, bitterns", "kept": ["the dagger bill", "the neck folded in an S",
                                                           "broad arched wings", "legs trailing straight behind"],
              "changed": ["the folded neck shows as a deep breast, the same on both faces", "the feet carry the stings"],
              "vessel": "no hull is a heron"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "feel": "Slow and long: deep beats, a wide turn, and a bill that reaches far ahead to spear."},
}
