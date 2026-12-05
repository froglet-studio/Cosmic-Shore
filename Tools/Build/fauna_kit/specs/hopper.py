"""Hopper (Dune Hopper): a springy grazer that bounds from food patch to food patch.

THE REAL ANIMAL: a jerboa / springhare - a small body, two great folded hind springs, a long balancing tail with a
tuft. It moves in bounds: a hard kick, a float, a land.
THE HYPERSEA'S: with no up the folded spring appears three times round the axis, a triskelion of Z-shaped springs
opened wide, each with a broad pad (a web between the spring's knee strut and a heel line) where it would land. The
balancing tail goes straight behind on the axis and carries the sting as its tuft. A child draws: a small dot, three
zig-zags, a long tail.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0.0, 0.0, -5.0], [0, 0, -9.0], [0, 0, -13.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -13.0], [0, 0, -22.0], [0, 0, -32.0], [0, 0, -42.0]], girth=(0.35, 0.08), design="whip",
               sway={"dir": "radial", "amp": 2.5, "waves": 1.0})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    spring = K.grown(f"Spring{k}", None, [P(1.2, -2.0), P(12.0, -3.0), P(7.0, -9.0), P(19.0, -12.0), P(15.0, -18.0), P(24.0, -21.0)],
                     girth=(0.7, 0.2), design="spar", sway={"dir": "radial", "amp": 3.5, "waves": 0.6, "pow": 1.3})
    heel = K.grown(f"Heel{k}", f"Spring{k}", [P(19.0, -12.0), P(23.0, -13.0), P(27.0, -16.0), P(29.0, -22.0)],
                   girth=(0.3, 0.1), design="vein", sway={"dir": "radial", "amp": 3.0, "waves": 0.7, "pow": 1.3})
    limbs += [spring, heel]
    membranes.append({"name": f"Pad{k}", "a": f"Heel{k}", "b": f"Spring{k}", "across": 5})
    at, axis = K.along(spring, 0.85)
    prisms.append({"name": f"Pad{k}Plate", "spindle": f"Spring{k}", "kind": "health", "at": at, "size": [0.5, 1.8, 3.0], "axis": axis})
    at, axis = K.along(heel, 0.8)
    prisms.append({"name": f"Heel{k}Plate", "spindle": f"Heel{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -45.0],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Hopper",
    "premise": "A Dune Hopper: a small grazer on three great folded springs that bounds from one food patch to the next. "
               "It is for delight and nervousness: it is always about to leap away.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "jerboas, springhares, kangaroo rats", "kept": ["folded Z hind springs", "a long balancing tail with a tuft", "bounding"],
              "changed": ["three springs round the axis (no up)", "a woven pad on each spring where it lands", "the tuft is the sting"],
              "vessel": "no hull is a jerboa"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 2.2, "glide": 0.45, "glide_turn": 10.0},
                   "feel": "It bounds: a hard kick, a float in which it turns sharply, a kick again. Nimble, nervous, quick to graze."},
}
