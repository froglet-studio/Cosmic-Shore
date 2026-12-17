"""Gull: the wheeling flock-bird of the murmurations - a stout body and a wing bent sharply at the elbow, the classic
gull-wing 'M', its hand swept back to a point.

THE REAL ANIMAL: a compact body, a short square tail, and long wings with an inner arm held out and a hand kinked
sharply back at the wrist; it wheels and hangs on the wind in loose circling flocks.
THE HYPERSEA'S: the bent wing is off the axis, so it appears twice (N=2): each wing is ONE kinked limb - arm straight
out, a hard elbow, the hand raked back to a sharp tip - with a broad inner panel and a narrow pointed outer panel woven
to a trailing vein. A short fan of three tail vanes sits round the sting on the axis.
1. A child draws: a stretched 'M' with a small dot in the middle and a short fan behind.
2. It moves: wheeling glides, the hand flexing at the kink, a lazy beat from the elbow out.
3. Vessels: no hull is a gull; the kinked M differs from the albatross's long straight arm and the swift's sickle.
4. No up: the wings are a mirrored pair (N=2); the tail fan is two vanes either side of an axial sting, so it reads.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -14.0]], girth=(1.5, 0.6), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -14.0], [0, 0, -18.0], [0, 0, -21.0]], girth=(0.4, 0.12), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.7})
beat = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.4}
limbs, membranes, prisms, vanes = [], [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    arm = K.grown(f"Arm{k}", "Core", [P(1.3, -3.0), P(7.0, -2.2), P(13.0, -2.0), P(17.0, -3.2), P(24.0, -9.0), P(31.0, -16.0)],
                  girth=(0.8, 0.12), design="spar", sway=beat,
                  barbs={"count": 6, "length": [2.6, 1.0], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.25})
    vein = K.grown(f"Trail{k}", "Core", [P(1.2, -9.0), P(8.0, -10.0), P(14.0, -9.0), P(19.0, -10.5), P(25.0, -13.5), P(31.0, -16.0)],
                   girth=(0.3, 0.08), design="vein", sway=dict(beat, phase=0.15))
    vane = K.grown(f"Vane{k}", "Core", [P(0.8, -13.0), P(2.5, -16.0), P(4.0, -19.0), P(5.2, -21.0)], girth=(0.3, 0.1),
                   design="vein", sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
    limbs += [arm, vein]
    vanes.append(vane)
    membranes.append({"name": f"Panel{k}", "a": f"Arm{k}", "b": f"Trail{k}", "across": 5})
    for tag, limb, t in (("a", arm, 0.8), ("b", vein, 0.55), ("c", vein, 0.3)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -24.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Gull",
    "premise": "The bent M-wing of the wheeling flocks: it hangs on the wind and circles, kinked at the elbow. The feeling "
               "is ease: loose, lazy, always turning.",
    "role": "omnivore",
    "symmetry": N,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "gulls, terns, kittiwakes", "kept": ["the elbow-kinked M wing", "a short tail fan", "wheeling glides"],
              "changed": ["each wing is one kinked limb woven to a trailing vein", "two identical faces, no up"],
              "vessel": "no hull is a gull"},
    "spindles": [core] + limbs + vanes + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "Loose and wheeling: it turns tight and easily, circling where others go straight."},
}
