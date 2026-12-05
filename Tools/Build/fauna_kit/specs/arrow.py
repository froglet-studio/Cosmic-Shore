"""Arrow Worm: a transparent dart of the HyperSea with a crown of grasping hooks round its mouth; it ambush-lunges.

THE REAL ANIMAL (Sagitta): a child draws a glass arrow, a crown of curved spines at the front, and flat fins at the
back. It hangs motionless, then darts forward in one flick and closes its hooks on what it hit.
THE HYPERSEA'S: (1) an arrow shaft, a claw crown, fletching. (2) still, then a single lunge. (3) the hulls are hard
deltas; this is a glass shaft with a crown. (4) with no up, N=3: the shaft stays on the axis, the hook crown is three
huge sickles flung out and curling back in round the crystal (an X end-on), and the fins become three wide fletch
vanes, a pair of ribs with a web between, so the long thin body still has a wide outline.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Shaft", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -28.0]], girth=(1.3, 0.5),
               design="core", sway={"dir": [1, 0, 0], "amp": 0.5, "waves": 0.5})
tail = K.grown("Tail", "Shaft", [[0, 0, -28.0], [0, 0, -32.0], [0, 0, -36.0], [0, 0, -39.0]], girth=(0.4, 0.12),
               design="spar", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, prisms, membranes = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the hook: a great sickle flung out from beside the mouth and curling back in, a grasping claw
    hook = K.grown(f"Hook{k}", None, [P(2.0, -0.3), P(14.0, -1.0), P(25.0, -5.0), P(29.0, -12.0), P(24.0, -18.0)],
                   girth=(0.7, 0.15), design="spar", sway={"dir": "radial", "amp": 2.5, "waves": 0.5, "phase": 0.0})
    # the fletch: two ribs swept out from the shaft with a glassy web between them
    lead = K.grown(f"VaneLead{k}", "Shaft", [P(1.0, -16.0), P(6.0, -18.0), P(12.0, -22.0), P(15.0, -28.0)],
                   girth=(0.6, 0.18), design="spar", sway={"dir": "tangent", "amp": 1.0, "waves": 0.5})
    trail = K.grown(f"VaneTrail{k}", "Shaft", [P(1.0, -24.0), P(5.0, -27.0), P(10.0, -30.0), P(13.0, -34.0)],
                    girth=(0.5, 0.15), design="spar", sway={"dir": "tangent", "amp": 1.0, "waves": 0.5})
    membranes.append({"name": f"Fletch{k}", "a": f"VaneLead{k}", "b": f"VaneTrail{k}", "across": 6})
    limbs += [hook, lead, trail]
    at, axis = K.along(hook, 0.75)
    prisms.append({"name": f"Claw{k}", "spindle": hook["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
    at, axis = K.along(lead, 0.8)
    prisms.append({"name": f"Fin{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -42.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Arrow",
    "premise": "An Arrow Worm: a glass dart grown round its Etherion, crowned with three great grasping sickles and "
               "fletched with three wide vanes. It is for the ambush: stillness, then one strike from nowhere.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chaetognatha (Sagitta)", "kept": ["the glass shaft", "the crown of grasping spines",
                                                         "the flat fins", "the ambush dart"],
              "changed": ["three sickles flung wide round the mouth, not a tight crown", "three fletch vanes, not two pairs of fins"],
              "vessel": "no hull is a glass arrow with a claw crown"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 4.5,
                   "feel": "Hangs dead still, then strikes: quick to full speed, heavy in the turn. RT whips the vanes."},
}
