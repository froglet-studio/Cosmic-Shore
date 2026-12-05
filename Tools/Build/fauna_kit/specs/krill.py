"""The Krill (Shard Krill): a tiny swarming shrimp of the HyperSea, all feathered swimmerets and a flick-fan tail.

THE REAL ANIMAL (Euphausia): a child draws a curved little shrimp, a comb of feathery legs underneath, and a fan of a
tail. It rows steadily with its swimmerets, and when something comes it FLICKS: the tail fan snaps and it shoots
backward out of the mouth's way.
THE HYPERSEA'S: (1) a child would draw a segmented stick, a comb of feathers, a fan. (2) it rows with metachronal
swimmerets, front to back a beat apart, and flicks. (3) no hull is a shrimp; the closest vessels are hard deltas,
and this is a soft segmented comb. (4) with no up, the trunk goes ON the axis (the signature SEGMENTED stick), the
one row of swimmerets underneath becomes THREE rows round it (a comb from every side), and the tail fan becomes three
uropod vanes spread round the telson, which carries the sting. Two long feelers sweep back from beside the
Etherion in each row, as a krill's antennae stream when it flicks backward.

For a rider: tiny, nimble and quick to start; it feeds ahead in small mouthfuls, and RT whips its swimmerets.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
HZ = 1.1                                   # the rowing beat: quick, a small animal
SEGS = [-5.0, -9.0, -13.0, -17.0, -21.0]   # where each pair of swimmerets leaves the trunk

trunk = K.grown("Trunk", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -22.0], [0, 0, -26.0]],
                girth=(1.5, 0.5), design="comb", sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.5})
telson = K.grown("Telson", "Trunk", [[0, 0, -26.0], [0, 0, -30.0], [0, 0, -34.0], [0, 0, -37.0]],
                 girth=(0.5, 0.15), design="spar", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the swimmerets: a comb of short feathered oars, each curling forward at its tip, rowing a beat behind the last
    for j, z0 in enumerate(SEGS):
        reach = 12.0 - 0.9 * j
        oar = K.grown(f"Oar{k}_{j}", "Trunk", [P(0.9, z0), P(reach * 0.45, z0 - 1.6), P(reach * 0.85, z0 - 1.2),
                                               P(reach, z0 + 0.8)],
                      girth=(0.45, 0.12), design="rachis", strands=2, section=2, step=1.4,
                      barbs={"count": 7, "length": [2.4, 0.8], "angle": 60.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.5},
                      sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.6, "phase": 0.9 * j})
        limbs.append(oar)
    # the uropod: a vane of the tail fan, flung out and back from the trunk's end beside the telson
    uro = K.grown(f"Uropod{k}", "Trunk", [P(0.8, -25.5), P(4.0, -27.5), P(7.5, -31.0), P(8.5, -34.0)],
                  girth=(0.6, 0.18), design="frond", sway={"dir": "radial", "amp": 1.8, "waves": 0.5})
    limbs.append(uro)
    # the feeler: from beside the Etherion, out wide and streaming back past the swimmerets
    feel = K.grown(f"Feeler{k}", None, [P(2.0, -0.6), P(12.0, -2.0), P(22.0, -7.0), P(27.0, -18.0), P(28.0, -30.0)],
                   girth=(0.25, 0.05), design="whip", sway={"dir": "tangent", "amp": 2.5, "waves": 1.4, "phase": 1.1 * k})
    limbs.append(feel)
    # prisms, outermost first: the fan vanes and the last swimmerets starve first
    at, axis = K.along(uro, 0.62)
    prisms.append({"name": f"Fan{k}", "spindle": uro["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.2], "axis": axis})
    oar = K.find(limbs, f"Oar{k}_1")
    at, axis = K.along(oar, 0.7)
    prisms.append({"name": f"Shell{k}", "spindle": oar["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Telson", "kind": "danger", "role": "stinger", "at": [0, 0, -39.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Krill",
    "premise": "A Shard Krill: a tiny swarming shrimp grown round its Etherion, a segmented trunk combed with three rows "
               "of feathered swimmerets that row a beat apart, a three-vaned tail fan and long streaming feelers. It is "
               "for the swarm: a glitter of small lives that scatter when something vast arrives.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": HZ,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Euphausiacea (krill)", "kept": ["the segmented trunk", "the comb of feathery swimmerets",
                                                       "the tail fan", "metachronal rowing", "streaming feelers"],
              "changed": ["three rows of swimmerets round the axis, not one underneath: no up",
                          "three uropod vanes round the telson", "the telson carries a sting"],
              "vessel": "no hull is a shrimp; this is a soft segmented comb, not a hard delta"},
    "spindles": [trunk] + limbs + [telson],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 26.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 4.0,
                   "feel": "Tiny and nimble: quick to start, quick to stop, sharp in the turn. RT whips the swimmerets."},
}
