"""ROOTVOLE: a blind tunneler that bores through flora beds and eats roots from below.

THE REAL ANIMAL: a vole or mole, a spade and a stubby tube, digging forward in short shoves.
THE HYPERSEA'S: with no up, the one pair of spade claws becomes three helical drill flutes twisting round the travel
axis; the stubby tube is the core, the short tail a whip. Evolved in burrowing-grazer lab (held-out 0.996).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -20.0]], girth=(1.3, 0.45), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -20.0], [0, 0, -26.0], [0, 0, -31.0], [0, 0, -34.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 1.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    T = 1.4
    R = 9.0
    pts = [K.polar(1.0, a, -3.0), K.polar(R * 0.6, a + T * 0.3, -5.5), K.polar(R, a + T * 0.65, -11.0),
           K.polar(R * 0.9, a + T, -17.0), K.polar(R * 0.7, a + T * 1.2, -21.0)]
    vane = K.grown(f"Vane{k}", "Core", pts, girth=(0.7, 0.2), design="spar", sway={"dir": "radial", "amp": 2.0, "waves": 0.6})
    limbs.append(vane)
    at, axis = K.along(vane, 0.65)
    prisms.append({"name": f"Scute{k}", "spindle": f"Vane{k}", "kind": "health", "at": at, "size": [0.6, 1.8, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -38.0],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Rootvole",
    "premise": 'a blind tunneler that bores through flora beds and eats roots from below.',
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "burrowing and grazing mammals", "kept": ["digging forelimbs", "grazing drift"],
              "changed": ["one-sided limbs repeated round the axis"], "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": 'It shoves forward in bores; the flutes spin the flora apart.'},
}
