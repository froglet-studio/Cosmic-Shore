"""GLASSCUD: a herd grazer with crystalline cud-plates that moves on before a meadow collapses.

THE REAL ANIMAL: a ruminant, a barrel body on four posts, heads down, drifting as a herd.
THE HYPERSEA'S: the barrel is the core, the four posts become two mirrored plated flanks (N=2) carrying the
cud-plates as health prisms. Evolved in burrowing-grazer lab (held-out 0.872, herd cohesion 0.894).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -20.0]], girth=(1.3, 0.45), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -20.0], [0, 0, -26.0], [0, 0, -31.0], [0, 0, -34.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 1.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    T = 0.15
    R = 11.0
    pts = [K.polar(1.0, a, -3.0), K.polar(R * 0.6, a + T * 0.3, -5.5), K.polar(R, a + T * 0.65, -11.0),
           K.polar(R * 0.9, a + T, -17.0), K.polar(R * 0.7, a + T * 1.2, -21.0)]
    vane = K.grown(f"Vane{k}", "Core", pts, girth=(0.7, 0.2), design="spar", sway={"dir": "radial", "amp": 2.0, "waves": 0.6})
    limbs.append(vane)
    at, axis = K.along(vane, 0.65)
    prisms.append({"name": f"Scute{k}", "spindle": f"Vane{k}", "kind": "health", "at": at, "size": [0.6, 1.8, 3.4], "axis": axis})
    at2, axis2 = K.along(vane, 0.95)
    prisms.append({"name": f"Plate{k}", "spindle": f"Vane{k}", "kind": "health", "at": at2, "size": [0.6, 1.6, 2.6], "axis": axis2})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -38.0],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Glasscud",
    "premise": 'a herd grazer with crystalline cud-plates that moves on before a meadow collapses.',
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
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0,
                   "feel": 'Heavy and steady; it grazes wide and turns like a herd.'},
}
