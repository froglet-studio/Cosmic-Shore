"""Wisp: the Dust Wisp, a gauzy drifting veil that lives in clouds of a hundred.

THE REAL ANIMAL: a child draws a scarf caught in the wind: a small knot and three long twisted ribbons. It drifts and
the ribbons turn slowly round it, rippling.
THE HYPERSEA'S: no up, so the scarf is three ribbons round the axis, each a gauze sheet woven between a leading and a
trailing spar that SPIRAL out and back, so the whole body is a slow, opened-out pinwheel of veils. Every veil ends in a
fringe of fine lines. The sting is a short whisker straight behind on the axis.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Knot", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0]], girth=(1.1, 0.4), design="core")
tail = K.grown("Whisker", "Knot", [[0, 0, -9.0], [0, 0.0, -16.0], [0, 0, -24.0], [0, 0, -30.0]], girth=(0.25, 0.06), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 1.0})
limbs, prisms, membranes = [], [], []
for k, a in enumerate(K.angles(N)):
    Q = lambda r, z, da, a=a: K.polar(r, a + da, z)     # a spiralling point: angle offset da (radians)
    lead = K.grown(f"Lead{k}", "Knot", [Q(1.0, -3.0, 0.0), Q(9.0, -2.5, 0.25), Q(18.0, -6.0, 0.55), Q(25.0, -12.0, 0.85), Q(28.0, -19.0, 1.1)],
                   girth=(0.45, 0.12), design="spar", sway={"dir": "tangent", "amp": 2.5, "waves": 0.8, "phase": 0.7 * k})
    trail = K.grown(f"Trail{k}", "Knot", [Q(1.0, -7.0, 0.0), Q(7.0, -10.0, 0.2), Q(13.0, -15.0, 0.45), Q(18.0, -20.0, 0.75), Q(20.0, -26.0, 1.0)],
                    girth=(0.4, 0.1), design="spar", sway={"dir": "tangent", "amp": 3.0, "waves": 1.0, "phase": 0.7 * k + 0.4})
    fringe = K.grown(f"Fringe{k}", f"Lead{k}", [Q(28.0, -19.0, 1.1), Q(31.0, -22.0, 1.25), Q(30.0, -25.0, 1.4), Q(33.0, -27.0, 1.55)],
                     girth=(0.2, 0.05), design="tendril", barbs={"count": 8, "length": [1.6, 0.4], "angle": 80.0, "sides": 2, "dir": "tangent", "flutter": 0.6},
                     sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "phase": 0.9 * k})
    limbs += [lead, trail, fringe]
    membranes.append({"name": f"Veil{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 6})
    at, axis = K.along(lead, 0.75)
    prisms.append({"name": f"Hem{k}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
    at, axis = K.along(trail, 0.8)
    prisms.append({"name": f"Seam{k}", "spindle": f"Trail{k}", "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Whisker", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Wisp",
    "premise": "A Dust Wisp: a knot of light trailing three spiralled gauze veils, turning slowly as it drifts. They come "
               "in clouds of a hundred, and the feeling is a soft shimmer you fly through.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "siphonophore drift, windblown silk (no single animal)", "kept": ["a twisted scarf of gauze", "a slow ripple"],
              "changed": ["three veils spiralled round the axis: no up", "a fringe of fine lines on every veil"],
              "vessel": "no hull is a veil"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 22.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 0.9,
                   "suction": {"shape": "ram", "radius": 20.0},
                   "feel": "It drifts and turns slowly; it sifts dust from round its knot as it goes, no waiting."},
}
