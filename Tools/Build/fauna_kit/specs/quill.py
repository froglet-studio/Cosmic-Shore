"""Quill Sparrow: a bristly little flocking puff of the HyperSea that bursts apart when anything stoops on it.

THE REAL ANIMAL (a sparrow, Passer): 1. a child draws a round fluffed ball, two stubby rounded wings and a short
square tail. 2. It moves in SCATTERS: a flock sits, then every bird bursts outward at once on short whirring wings.
3. The Sparrow hull is a hard delta; this is a round bristling puff, nothing like it.
4. With no up, the two stubby wings become FIVE short rounded fans splayed out round a tiny body, a bristling star
seen from ahead; the fluff becomes bristles (quills) standing out from every fan edge. The short tail stays on the axis.
THE HYPERSEA'S: body plan "a bristling star of stubby fans": each fan is a short bristled rachis and a curved rake with a
membrane between, opened wide (almost flat to the travel axis); a stub tail carries the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0]], girth=(1.2, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -8.0], [0.0, 0.0, -12.0], [0, 0, -16.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.8})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    whirr = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.3}
    vane = K.grown(f"Vane{k}", "Core", [P(1.0, -2.2), P(6.0, -1.4), P(11.5, -2.4), P(16.0, -5.0), P(18.5, -8.5)],
                   girth=(0.6, 0.15), design="rachis", sway=whirr,
                   barbs={"count": 12, "length": [3.5, 2.0], "angle": 75.0, "sides": 2, "dir": K.polar(1.0, a, 0.0),
                          "flutter": 0.7})
    rake = K.grown(f"Rake{k}", "Core", [P(1.0, -5.5), P(5.5, -6.8), P(10.5, -8.6), P(15.0, -9.6), P(18.5, -8.5)],
                   girth=(0.45, 0.12), design="vein", sway=dict(whirr, phase=0.6))
    limbs += [vane, rake]
    webs.append({"name": f"Fan{k}", "a": f"Vane{k}", "b": f"Rake{k}", "across": 5})
    for tag, limb, t in (("a", vane, 0.85), ("b", rake, 0.6)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -18.5],
               "size": [0.6, 0.6, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Quill",
    "premise": "A Quill Sparrow: a bristling puff of five stubby fans round its Etherion. A flock of them sits like "
               "thistledown until a shadow falls, then bursts apart in every direction. It is for the scatter.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Passer (sparrows) and their flocks",
              "kept": ["a round fluffed body", "short rounded wings", "the sudden whirring scatter"],
              "changed": ["five stubby fans round the axis: no up", "the fluff is bristling quill barbs",
                          "the short tail hides a sting"],
              "vessel": "the Sparrow hull is a hard delta; this is a round bristling star"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 26.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 4.0,
                   "feel": "Light and jumpy: it starts and stops in an instant and snaps sideways. Scatter, don't race."},
}
