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

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Arrow's own anatomy for each element ----
hooks = [K.find(limbs, f"Hook{k}") for k in range(N)]
vanes = [K.find(limbs, f"VaneLead{k}") for k in range(N)]
trails = [K.find(limbs, f"VaneTrail{k}") for k in range(N)]


def dart():
    """TIME, the dart: glee. A streamer flies from the bend of each sickle, flung out and back past the fletching."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r, z = K.rz(K.along(hooks[k], 0.72)[0])
        add.append(K.grown(f"Stream{k}", hooks[k]["name"], [P(r, z), P(r + 4.0, z - 7.0), P(r + 6.5, z - 15.0), P(r + 9.0, z - 22.0)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the dart: glee. Gone in one flick, three streamers writing where it was.", "add": add}


def gaff():
    """CHARGE, the gaff: a barbed hook spur runs out from each sickle's point, thorns along it turned back."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r, z = K.rz(hooks[k]["path"][-1])
        add.append(K.grown(f"Gaff{k}", hooks[k]["name"], [P(r, z), P(r + 6.0, z - 4.0), P(r + 13.0, z - 5.0), P(r + 19.0, z - 2.0), P(r + 21.0, z + 2.0)],
                           girth=(0.4, 0.06), design="spar",
                           barbs={"count": 7, "length": [2.2, 0.6], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.2}))
    return {"feeling": "the gaff: beauty with a hook in it. Every sickle ends in a barbed spur.", "add": add}


def keel():
    """MASS, the keel: braces lock each sickle to its fletch, and a short broad fan stands behind the vanes."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        p, q = K.along(hooks[k], 0.85)[0], K.along(vanes[k], 0.85)[0]
        brace = K.grown(f"Brace{k}", hooks[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        brace["to_limb"] = vanes[k]["name"]
        add.append(brace)
        r, z = K.rz(trails[k]["path"][-1])
        add.append(K.grown(f"FanA{k}", trails[k]["name"], [P(r, z), K.polar(r + 6.0, a + 0.3, z - 1.5), K.polar(r + 10.0, a + 0.45, z - 2.5)],
                           girth=(0.5, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", trails[k]["name"], [P(r, z), K.polar(r + 6.0, a - 0.3, z - 1.5), K.polar(r + 10.0, a - 0.45, z - 2.5)],
                           girth=(0.5, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 5})
    return {"feeling": "the keel: patience. Braced sickles, broad fans, it waits like stone.", "add": add, "membranes": webs}


def drift():
    """SPACE, the drift: from each fletch tip a pair of threads hangs far out, a torn pennant between them, and a third
    thread falls from the sickle's point; gaps between all of them."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for i, (limb, out, drop) in enumerate(((vanes[k], 16.0, 9.0), (trails[k], 14.0, 5.0))):
            r, z = K.rz(limb["path"][-1])
            add.append(K.grown(f"Thread{k}{i}", limb["name"], [P(r, z), P(r + out * 0.4, z - drop * 0.3), P(r + out * 0.75, z - drop * 0.7), P(r + out, z - drop)],
                               girth=(0.14, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.0, "waves": 1.2, "pow": 1.2, "phase": 0.7 * i}))
        webs.append({"name": f"Pennant{k}", "a": f"Thread{k}0", "b": f"Thread{k}1", "across": 4})
        r, z = K.rz(hooks[k]["path"][-1])
        add.append(K.grown(f"Thread{k}2", hooks[k]["name"], [P(r, z), P(r + 5.0, z - 3.0), P(r + 10.0, z - 4.0), P(r + 15.0, z - 6.0)],
                           girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 1.6}))
    return {"feeling": "the drift: loneliness. Torn pennants trailing a crown far from home.", "add": add, "membranes": webs}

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
    "forms": {"Time": dart(), "Charge": gaff(), "Mass": keel(), "Space": drift()},
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 4.5,
                   "feel": "Hangs dead still, then strikes: quick to full speed, heavy in the turn. RT whips the vanes."},
}
