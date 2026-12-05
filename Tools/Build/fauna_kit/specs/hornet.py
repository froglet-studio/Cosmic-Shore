"""HORNET: a hunting flyer of the HyperSea, the single body of a hornet swarm.

THE REAL ANIMAL: a short fore-body, a pinched waist thin as a thread, and a fat banded pod behind it; two pairs of
narrow wings close together. It moves in fast straight darts, hunting.
THE HYPERSEA'S: the fore-body is a short core, the waist a thin stalk on the axis, and the banded pod is built of four
staves bulging out from the waist and closing again at the sting, woven between and ringed with band prisms (the
stripes). With no up the wing pairs become two opposite twin-blades (N=2), narrow and swept. Unlike the Bee (three vanes
round a straight spine, no waist) its signature is the pinched waist and the bulging banded pod.

1. A child draws: a small ball, a thin waist, a striped egg, narrow wings.
2. It moves: a fast straight dart and a sudden strike.
3. Vessels: no hull is a hornet.
4. No up: N=2 wings, the pod is round so it needs no up; the waist and striped egg stay on the axis.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.0], [0, 0, -6.5]], girth=(1.3, 0.8), design="core")
waist = K.grown("Waist", "Core", [[0, 0, -6.5], [0, 0, -8.0], [0, 0, -9.5]], girth=(0.35, 0.3), design="spar")
gaster = K.grown("Gaster", "Waist", [[0, 0, -9.5], [0, 0, -15.0], [0, 0, -21.0], [0, 0, -26.0]], girth=(0.6, 0.2), design="core")
tail = K.grown("Tail", "Gaster", [[0, 0, -26.0], [0, 0, -28.0], [0, 0, -30.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
limbs, membranes, prisms = [], [], []
buzz = {"dir": [0, 1, 0], "amp": 3.5, "waves": 0.5, "pow": 1.5}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fore = K.grown(f"ForeBlade{k}", "Core", [P(1.0, -2.2), P(6.0, -3.0), P(12.0, -6.0), P(17.0, -10.0), P(19.0, -13.0)],
                   girth=(0.5, 0.1), design="spar", sway=buzz)
    foret = K.grown(f"ForeVein{k}", "Core", [P(1.0, -4.0), P(6.0, -6.0), P(11.0, -9.0), P(16.0, -12.0), P(19.0, -13.0)],
                    girth=(0.25, 0.07), design="vein", sway=dict(buzz, phase=0.2))
    hind = K.grown(f"HindBlade{k}", "Core", [P(1.0, -5.0), P(5.0, -7.5), P(9.0, -11.0), P(12.0, -15.0), P(13.0, -17.0)],
                   girth=(0.35, 0.08), design="spar", sway=dict(buzz, phase=0.4))
    limbs += [fore, foret, hind]
    membranes.append({"name": f"ForePane{k}", "a": fore["name"], "b": foret["name"], "across": 5})
staves = []
for k, a in enumerate(K.angles(4, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    s = K.grown(f"Stave{k}", "Gaster", [P(0.4, -10.0), P(4.5, -13.0), P(6.0, -17.5), P(5.0, -22.0), P(0.6, -25.5)],
                girth=(0.4, 0.2), design="rib",
                barbs={"count": 6, "length": [1.2, 1.2], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.1},
                sway={"dir": "radial", "amp": 0.3, "waves": 0.8})
    staves.append(s)
limbs += staves
for k in range(0, 4, 2):
    membranes.append({"name": f"PodWeb{k}", "a": staves[k]["name"], "b": staves[k + 1]["name"], "across": 4})
# the bands: health prisms ringing the pod, outer limbs first
for k, s in enumerate(staves):
    for tag, t in (("a", 0.35), ("b", 0.6)):
        at, axis = K.along(s, t)
        prisms.append({"name": f"Band{k}{tag}", "spindle": s["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 1.4], "axis": axis})
for k in range(N):
    at, axis = K.along(limbs[3 * k], 0.8)
    prisms.append({"name": f"Plate{k}", "spindle": limbs[3 * k]["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Hornet",
    "premise": "A hunting flyer grown round its crystal: two pairs of narrow blades, a waist pinched thin as thread, and "
               "a banded pod that ends in a sting. It is for the menace of a swarm that hunts together.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vespa (hornet)", "kept": ["the pinched waist", "the banded pod", "two pairs of narrow wings", "the sting"],
              "changed": ["two identical faces: the wings mirrored", "the pod is staves ringed with band prisms"],
              "vessel": "no hull is a hornet"},
    "spindles": [core, waist, gaster] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "feel": "A hunter: fast straight darts and a hard whip of the banded pod. It turns sharp."},
}
