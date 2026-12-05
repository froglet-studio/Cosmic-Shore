"""Heron: the Gyre Heron, a stilt-spar wading hunter with a spear bill straight ahead on the axis.

THE REAL ANIMAL: a child draws a long dagger beak, a small body and two tall bent stilts. It stands still, then
strikes in one fast stab.
THE HYPERSEA'S: the bill is its signature, so it goes ON the axis, straight ahead of the crystal (the lead). The
stilts cannot be on the axis, so they are three: tall jointed spars thrown wide and forward to a knee, then raked far
back to a splayed toe, a tripod you could stand on. A short plumed shank trails behind and carries the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
bill = K.grown("Bill", None, [[0, 0, 1.6], [0, 0, 4.5], [0, 0, 7.5], [0, 0, 10.0]], girth=(0.7, 0.12), design="spar")
core = K.grown("Keel", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(1.2, 0.5), design="core")
shank = K.grown("Shank", "Keel", [[0, 0, -13.0], [0, 0, -22.0], [0, 0, -32.0], [0, 0, -42.0]], girth=(0.4, 0.1), design="whip",
                barbs={"count": 10, "length": [2.2, 0.6], "angle": 60.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.5},
                sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    stilt = K.grown(f"Stilt{k}", None, [P(1.6, -2.0), P(9.0, -1.5), P(19.0, -0.5), P(25.0, -8.0), P(29.0, -20.0), P(31.0, -27.0)],
                    girth=(0.55, 0.15), design="spar", sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "phase": 0.9 * k})
    toe = K.grown(f"Toe{k}", f"Stilt{k}", [P(31.0, -27.0), P(36.0, -26.0), P(40.0, -28.5), P(43.0, -27.5)],
                  girth=(0.3, 0.08), design="spar", sway={"dir": "tangent", "amp": 0.8, "waves": 0.6})
    limbs += [stilt, toe]
    at, axis = K.along(toe, 0.5)
    prisms.append({"name": f"Spur{k}", "spindle": f"Toe{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
    at, axis = K.along(stilt, 0.72)
    prisms.append({"name": f"Shin{k}", "spindle": f"Stilt{k}", "kind": "health", "at": at, "size": [0.6, 1.4, 3.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Shank", "kind": "danger", "role": "stinger", "at": [0, 0, -45.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Heron",
    "premise": "The Gyre Heron: a spear bill on a tripod of tall raked stilts. It waits almost still in the drift, sees "
               "only close, and strikes with sudden, violent speed.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "herons, egrets (Ardeidae)", "kept": ["the dagger bill straight ahead", "tall bent stilts", "a still wait then a stab"],
              "changed": ["three stilts round the axis: no up", "the stilts splay to toes, a tripod"],
              "vessel": "no hull is a wading bird"},
    "spindles": [bill, core] + limbs + [shank],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0, "speed_ease": 5.0,
                   "aim_cone": 30.0,
                   "feel": "Short senses, narrow aim: hang still, then the strike flings you to full speed at once down the bill."},
}
