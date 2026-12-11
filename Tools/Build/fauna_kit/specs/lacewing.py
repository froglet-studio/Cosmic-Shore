"""Lacewing: a glass-winged drifter of the HyperSea, a tiny bright body under a tent of four long netted wings.

THE REAL ANIMAL: a tiny slender green body, four long narrow glassy wings netted with fine veins and held roof-like
over the back, very long thin antennae; it flutters weakly and drifts at dusk, wings shimmering.
THE HYPERSEA'S: no up, so the roof of wings becomes a TENT all round the axis: four long narrow netted vanes, one per
quarter, each a fine membrane densely woven (the netting) between a stiff costa and a thin hind vein, swept back and
held close, longer than the body several times over. The body is a tiny core with a short stub for the sting. Two
long fine feelers lead the crystal. No hull is a lacewing.
Step 1: child draws a tiny stick, four long see-through leaves folded back, two long hairs. Moves: a weak shimmering flutter.
No up: four folded vanes round a tiny body read as a lacewing's roofed wings seen end-on from any side.
Plan: a FOLDED TENT of four long narrow netted vanes round a tiny core (N = 4, wings swept close, not spread);
distinct from the Dragonfly (two pairs spread flat on a long tail), the Moth (broad spread fore/hind pairs), the
Mayfly (rod and three filaments) and the Butterfly (one ribbed fan a side).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.0], [0, 0, -7.0], [0, 0, -9.0]], girth=(1.0, 0.4), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -9.0], [0, 0, -16.0], [0, 0, -23.0], [0, 0, -29.0]], girth=(0.35, 0.12), design="spar",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": "radial", "amp": 2.5, "waves": 0.5, "pow": 1.3, "phase": 0.25 * k}
    costa = K.grown(f"Costa{k}", "Core", [P(0.8, -2.4), P(5.0, -5.0), P(9.5, -11.0), P(14.0, -19.0), P(17.5, -27.0)],
                    girth=(0.4, 0.1), design="spar", sway=beat)
    vein = K.grown(f"Vein{k}", "Core", [P(0.8, -4.5), P(3.0, -10.0), P(6.5, -17.5), P(11.5, -24.0), P(17.5, -27.0)],
                   girth=(0.25, 0.08), design="vein", sway=dict(beat, phase=0.25 * k + 0.1))
    limbs += [costa, vein]
    membranes.append({"name": f"Net{k}", "a": f"Costa{k}", "b": f"Vein{k}", "across": 11})
    at, axis = K.along(costa, 0.72)
    prisms.append({"name": f"Glass{k}", "spindle": costa["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Feeler{k}", "Core", [P(1.0, -1.6), P(2.2, 1.5), P(4.0, 4.5), P(6.5, 7.0)], girth=(0.2, 0.06), design="whip",
                         sway={"dir": "radial", "amp": 1.0, "waves": 0.8}))
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -31.0],
               "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Lacewing",
    "premise": "A glass-winged drifter grown round its crystal: a tiny bright body inside a tent of four long netted vanes, "
               "two fine feelers ahead. It is for the shimmer of a dusk swarm seen against the light.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.2,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Neuroptera: Chrysopidae (green lacewings)",
              "kept": ["four long narrow netted glassy wings held roof-like", "a tiny body", "long fine antennae", "a weak shimmering flutter"],
              "changed": ["the roof of wings is a tent all round the axis: no up", "a sting on the body's stub"],
              "vessel": "no hull is a lacewing"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 20.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4,
                   "feel": "Light and fluttery: it shimmers and drifts, nimble but never fast."},
}
