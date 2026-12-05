"""Salp: a wheel of translucent jet-pulsing barrels, linked at their ends round one short hub.

THE REAL ANIMAL (Thalia, Salpa): a clear barrel with muscle hoops that squeezes water out of its back end to jet
forward; aggregates link into chains and wheels. A child draws a ring of little barrels joined in the middle.
THE HYPERSEA'S: the wheel is the design. Five barrels (each two hoop-lines woven into a clear sheet) ride five
sideways stalks from a short hub, so end-on it is a five-spoked wheel and from the side a fan of barrels. It jets:
kick, glide, kick.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
core = K.grown("Hub", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -13.0]], girth=(1.4, 0.5), design="core")
tail = K.grown("Jet", "Hub", [[0, 0, -13.0], [0, 0, -19.0], [0, 0, -25.0], [0, 0, -30.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    stalk = K.grown(f"Stalk{k}", "Hub", [P(1.0, -5.0), P(6.0, -5.5), P(11.0, -7.5), P(16.0, -8.0)], girth=(0.7, 0.3),
                    design="spar", sway={"dir": "radial", "amp": 1.5, "waves": 0.5})
    hoop_a = K.grown(f"HoopA{k}", f"Stalk{k}", [P(16.0, -8.0), P(21.0, -5.5, 0.10), P(28.0, -6.0, 0.13), P(34.0, -9.0, 0.10)],
                     girth=(0.5, 0.15), design="spar", sway={"dir": "radial", "amp": 2.5, "waves": 0.6})
    hoop_b = K.grown(f"HoopB{k}", f"Stalk{k}", [P(16.0, -8.0), P(21.0, -11.0, -0.10), P(28.0, -12.5, -0.13), P(34.0, -10.0, -0.10)],
                     girth=(0.5, 0.15), design="spar", sway={"dir": "radial", "amp": 2.5, "waves": 0.6})
    limbs += [stalk, hoop_a, hoop_b]
    webs.append({"name": f"Barrel{k}", "a": f"HoopA{k}", "b": f"HoopB{k}", "across": 6})
    at, axis = K.along(hoop_a, 0.75)
    prisms.append({"name": f"HoopPlateA{k}", "spindle": f"HoopA{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
    at, axis = K.along(hoop_b, 0.5)
    prisms.append({"name": f"HoopPlateB{k}", "spindle": f"HoopB{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Jet", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Salp",
    "premise": "A wheel of clear barrels linked round one short hub, jetting through the HyperSea in pulses. "
               "It is for the quiet pleasure of a thing that breathes as it swims.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.55,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Thaliacea (salps, salp wheels)", "kept": ["clear barrels with hoops", "linked into a wheel", "jet pulses"],
              "changed": ["five barrels round the axis: no up", "a short jet trails the sting"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "suction": {"shape": "ram", "radius": 18.0},
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 1.9, "glide": 0.6, "glide_turn": 9.0},
                   "feel": "It jets: a hard kick, then a glide you steer in. Hold RT to filter what passes through the wheel."},
}
