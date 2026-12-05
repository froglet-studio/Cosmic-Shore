"""Copepod: a teardrop drifter of the HyperSea held between two enormous sideways feelers; it escapes in jumps.

THE REAL ANIMAL (Calanus): a child draws a teardrop and two huge feelers held straight out sideways like a
tightrope walker's pole. It hangs still, then JUMPS: a burst of kicks fires it forward many body lengths.
THE HYPERSEA'S: (1) a teardrop, a crossbar of feelers, a little forked tail. (2) hang, then explosive jump (pulse
motion with a huge kick). (3) no hull is a teardrop with a pole. (4) with no up, N=2: the two feelers ARE the
mirror pair, flung out to radius ~44 and barely swept back; the teardrop is two bulging ribs with a membrane each,
and the furca is a pair of short vanes beside the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -18.0]], girth=(1.6, 0.5),
               design="core", sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.4})
tail = K.grown("Tail", "Core", [[0, 0, -18.0], [0, 0, -22.0], [0, 0, -26.0], [0, 0, -29.0]], girth=(0.4, 0.12),
               design="spar", sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.8})
limbs, prisms, membranes = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the teardrop: a fat rib bulging out at the front and closing to the tail, and an inner rib to weave against
    rib = K.grown(f"Rib{k}", "Core", [P(1.2, -2.5), P(6.5, -4.5), P(7.5, -9.0), P(5.0, -14.0), P(1.6, -18.0)],
                  girth=(0.8, 0.3), design="spar", sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
    inner = K.grown(f"Inner{k}", "Core", [P(1.0, -3.0), P(3.5, -5.0), P(4.0, -9.0), P(2.8, -13.0), P(1.0, -17.0)],
                    girth=(0.6, 0.25), design="spar", sway={"dir": "radial", "amp": 0.4, "waves": 0.5})
    membranes.append({"name": f"Drop{k}", "a": f"Inner{k}", "b": f"Rib{k}", "across": 6})
    # the feeler: from beside the crystal straight out sideways, enormous, tips drooping only a little back
    feel = K.grown(f"Feeler{k}", None, [P(2.0, -0.4), P(14.0, -0.8), P(26.0, -2.0), P(37.0, -4.5), P(45.0, -8.0)],
                   girth=(0.5, 0.12), design="rachis", strands=2, section=2, step=1.6,
                   barbs={"count": 9, "length": [2.0, 0.8], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.4},
                   sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.6, "phase": 0.0})
    # the furca: a short forked vane beside the tail
    furca = K.grown(f"Furca{k}", "Core", [P(0.6, -17.5), P(2.5, -22.0), P(4.5, -28.0), P(5.2, -31.0)],
                    girth=(0.5, 0.15), design="frond", sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
    limbs += [rib, inner, feel, furca]
    at, axis = K.along(feel, 0.8)
    prisms.append({"name": f"Tip{k}", "spindle": feel["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
    at, axis = K.along(rib, 0.45)
    prisms.append({"name": f"Shell{k}", "spindle": rib["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Copepod",
    "premise": "A teardrop drifter grown round its Etherion, balanced between two enormous feathered feelers held out "
               "sideways. It is for the startle: a still speck that vanishes in one explosive jump.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Copepoda (Calanus)", "kept": ["the teardrop body", "the enormous sideways first feelers",
                                                     "the forked furca", "the escape jump"],
              "changed": ["the furca is a mirrored pair of vanes beside a sting", "the teardrop is woven in two mirrored halves"],
              "vessel": "no hull is a teardrop on a crossbar"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 2.6, "glide": 0.4, "glide_turn": 10.0},
                   "feel": "Hangs, then JUMPS: each pulse fires it far ahead and it turns in the drift between kicks."},
}
