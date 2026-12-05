"""Ion Beetle: a slow, armoured grazer of the HyperSea that shuts itself inside two great clamshell plates.

THE REAL ANIMAL: a child draws a beetle as a fat oval split down the middle by two wing-cases, and a stubby rear.
It plods; when it moves the cases part a little and close again.
THE HYPERSEA'S: with no up, the two wing-cases become TWO mirrored clamshells round the travel axis (N = 2), each a
broad domed shell woven between an outer rim and an inner seam, opened out wide. The heavy plates ride the rims; a
short blunt spur on the axis carries the sting. No hull is this (no Beetle vessel).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -14.0], [0, 0, -20.0]], girth=(1.7, 0.6), design="core")
spur = K.grown("Spur", "Core", [[0, 0, -20.0], [0, 0, -25.0], [0, 0, -30.0]], girth=(0.6, 0.18), design="spar",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.6})
limbs, membranes, prisms = [], [], []
clap = {"dir": "radial", "amp": 1.6, "waves": 0.5}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", None, [P(1.6, -1.8), P(12.0, -3.0), P(22.0, -8.0), P(23.0, -16.0), P(15.0, -22.0)],
                  girth=(1.0, 0.35), design="spar", sway=clap)
    seam = K.grown(f"Seam{k}", None, [P(1.8, -2.4), P(7.0, -5.0), P(11.0, -10.0), P(10.5, -16.0), P(6.0, -20.0)],
                   girth=(0.7, 0.25), design="rib", sway=dict(clap, phase=0.4))
    limbs += [rim, seam]
    membranes.append({"name": f"Shell{k}", "a": f"Rim{k}", "b": f"Seam{k}", "across": 8})
    for i, t in enumerate((0.45, 0.68, 0.9)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Plate{k}{i}", "spindle": f"Rim{k}", "kind": "health", "at": at,
                       "size": [0.9, 3.4, 5.0], "axis": axis})
    at, axis = K.along(seam, 0.7)
    prisms.append({"name": f"Scute{k}", "spindle": f"Seam{k}", "kind": "health", "at": at, "size": [0.7, 2.0, 3.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Spur", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Beetle",
    "premise": "The Ion Beetle: a slow grazer shut inside three great clamshells, heavy with plates. It is for "
               "patience and toughness: few of them, hard to crack, plodding through the flora.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "beetles (Coleoptera), clams", "kept": ["two wing-cases", "a plodding clap"],
              "changed": ["the cases are mirrored round the axis and opened wide as clamshells", "no legs or head"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [spur],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 19.0, "mouth_reach": 34.0, "attack": "lunge", "turn_rate": 4.0, "speed_ease": 1.6,
                   "feel": "Heavy and armoured: slow to start, slow to turn, and very hard to stop."},
}
