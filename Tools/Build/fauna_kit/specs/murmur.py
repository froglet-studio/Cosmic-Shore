"""Murmur (starling-like): the archetypal murmuration flyer, a small four-pointed star of woven deltas.

THE REAL ANIMAL: a child draws a pointed spindle body, two sharp triangular wings, a short square tail. It flies in
quick flutter-and-glide bursts.
THE HYPERSEA'S: with no up the two pointed wings become FOUR long swept vanes set in an X round the crystal (a
star: the star-ling), each a membrane between a leading spar and a hind vein. The short square tail becomes a
four-sided fan (a sheet between neighbouring tail spars) round the axis stub that carries the sting. Small and light: hundreds fly at once.
Step 1: (1) a spindle, four triangles, a stub. (2) flutter then glide. (3) no hull is a starling. (4) the wings repeat
four times as a star; the body and tail stay on the axis.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.1, 0.4), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -12.0], [0, 0, -15.0], [0, 0, -18.0], [0, 0, -20.0]], girth=(0.5, 0.15), design="spar",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": "tangent", "amp": 3.5, "waves": 0.7, "pow": 1.5}
    lead = K.grown(f"Lead{k}", "Core", [P(1.1, -2.0), P(8.0, -3.0), P(15.0, -6.5), P(21.0, -11.0), P(25.0, -15.0)],
                   girth=(0.6, 0.12), design="spar", sway=beat)
    trail = K.grown(f"Trail{k}", "Core", [P(0.9, -6.5), P(7.0, -8.0), P(13.0, -10.5), P(19.0, -13.0), P(25.0, -15.0)],
                    girth=(0.35, 0.1), design="vein", sway=dict(beat, phase=0.6))
    fan = K.grown(f"Fan{k}", "Core", [P(0.8, -10.5), P(2.5, -13.0), P(5.0, -16.0), P(7.5, -19.5)],
                  girth=(0.35, 0.1), design="vein", sway={"dir": "tangent", "amp": 0.8, "waves": 0.6})
    limbs += [lead, trail, fan]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 5})
    at, axis = K.along(lead, 0.8)
    prisms.append({"name": f"Plate{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
for k in range(N):                                         # the short square tail, fanned: a sheet between neighbouring tail feathers
    membranes.append({"name": f"Tailfan{k}", "a": f"Fan{k}", "b": f"Fan{(k + 1) % N}", "across": 4})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -22.0],
               "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Murmur",
    "premise": "The single flyer of a murmuration: a small pointed body with four swept deltas set as a star round its "
               "light, a stub of tail behind. Alone it is nothing much; in its hundreds it is the sky turning.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sturnus vulgaris (common starling)", "kept": ["pointed triangular wings", "short square tail",
                                                                     "flutter-and-glide"],
              "changed": ["four wings in an X: no up", "the Etherion is the beak"],
              "vessel": "no hull is a starling"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 0.9, "kick": 1.4, "glide": 0.8, "glide_turn": 9.0},
                   "feel": "Nimble and twitchy: flutter, glide, flutter; it turns on a feather like the flock it came from."},
}
