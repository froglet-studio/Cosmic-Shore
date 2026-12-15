"""Quill Sparrow: a bristly little flocking puff of the HyperSea that bursts apart when anything stoops on it.

THE REAL ANIMAL (a sparrow, Passer): 1. a child draws a round fluffed ball, two stubby rounded wings and a short
square tail. 2. It moves in SCATTERS: a flock sits, then every bird bursts outward at once on short whirring wings.
3. The Sparrow hull is a hard delta; this is a round bristling puff, nothing like it.
4. With no up, the two stubby wings become FIVE short rounded fans splayed out round a tiny body, a bristling star
seen from ahead; the fluff becomes bristles (quills) standing out from every fan edge. The short tail stays on the axis.
THE HYPERSEA'S: body plan "a bristling star of stubby fans": each fan is a short bristled rachis and a curved rake with a
membrane between, opened wide (almost flat to the travel axis); a stub tail carries the sting.
"""
import os
import math
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0]], girth=(1.2, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -8.0], [0.0, 0.0, -12.0], [0, 0, -16.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.8})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    whirr = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.3}
    vane = K.grown(f"Vane{k}", "Core", [P(1.0, -2.2), P(6.0, -1.4), P(11.5, -2.4), P(16.0, -5.0), P(18.5, -8.5)],
                   girth=(0.6, 0.15), design="rachis", sway=whirr,
                   barbs={"count": 12, "length": [3.5, 2.0], "angle": 75.0, "sides": 2, "dir": K.polar(1.0, a, 0.0),
                          "flutter": 0.7})
    rake = K.grown(f"Rake{k}", "Core", [P(1.0, -5.5), P(5.5, -6.8), P(10.5, -8.6), P(15.0, -9.6), P(18.5, -8.5)],
                   girth=(0.45, 0.12), design="vein", sway=dict(whirr, phase=0.6))
    limbs += [vane, rake]
    webs.append({"name": f"Fan{k}", "a": f"Vane{k}", "b": f"Rake{k}", "across": 5})
    for tag, limb, t in (("a", vane, 0.85), ("b", rake, 0.6)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -18.5],
               "size": [0.6, 0.6, 4.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Quill's own anatomy for each element, on the one body above ----
# The body is short (the sting's front is z -16.5), so every form spreads OUTWARD from the fan tips, never back.
vane_of = [K.find(limbs, f"Vane{k}") for k in range(N)]
rake_of = [K.find(limbs, f"Rake{k}") for k in range(N)]


def off(limb, t, dr, dz, turn=0.0):
    """A point dr further out and dz along from the point a share t down `limb`, turned `turn` degrees round the axis."""
    p = K.along(limb, t)[0]
    r, z = K.rz(p)
    return K.polar(r + dr, math.atan2(p[1], p[0]) + math.radians(turn), z + dz)


def whirr():
    """TIME, the whirr: joy. A streamer flies from every fan tip and swirls round behind the next, so the scatter
    spins a pinwheel of light. Nothing else: a Time body is the base body going faster."""
    add = []
    for k in range(N):
        v = vane_of[k]
        add.append(K.grown(f"Stream{k}", v["name"], [off(v, 1.0, 0, 0), off(v, 1.0, 4, -2, 8), off(v, 1.0, 8, -4, 17), off(v, 1.0, 11, -6, 26), off(v, 1.0, 13, -7.5, 34)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the whirr: joy. It bursts away and its streamers spin a pinwheel.", "add": add}


def thistle():
    """CHARGE, the thistle: pretty and prickling. From every fan tip a long claw (about 17 u) curls round into the
    gap beside it and forward to the crystal's plane, so the puff closes like a burr; the rakes bristle forward."""
    add, change = [], {}
    for k in range(N):
        v = vane_of[k]
        add.append(K.grown(f"Claw{k}", v["name"], [off(v, 1.0, 0, 0), off(v, 1.0, 4, 2, 10), off(v, 1.0, 7, 4.5, 20), off(v, 1.0, 8, 6.5, 30), off(v, 1.0, 7, 7.8, 38)],
                           girth=(0.4, 0.05), design="spar", barbs=False))
        change[rake_of[k]["name"]] = {"barbs": {"count": 8, "length": [2.2, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.8}}
    return {"feeling": "the thistle: pretty and prickling. Clawed like a burr; it pricks the hand that grabs.",
            "add": add, "change": change}


def elder():
    """MASS, the elder: calm. A strut braces every fan's quill to its rake, and each fan tip spreads into a broad
    short paddle, wide round the axis and short outward. It is armoured and heavy; it no longer needs to scatter.
    (Struts ringing fan to fan read as the Nettle, 0.47 under the 0.522 bar; long paddles straight out read as the
    Brittlestar. Wide and short, they clear both.)"""
    add, webs = [], []
    for k in range(N):
        v, r = vane_of[k], rake_of[k]
        p, q = K.along(v, 0.5)[0], K.along(r, 0.6)[0]
        mid = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2]
        brace = K.grown(f"Brace{k}", v["name"], [p, mid, q], girth=(0.36, 0.26), design="rib", step=2.0)
        brace["to_limb"] = r["name"]
        add.append(brace)
        for h, turn in enumerate((-14.0, 14.0)):
            add.append(K.grown(f"Paddle{k}{h}", v["name"], [off(v, 1.0, 0, 0), off(v, 1.0, 3.0, -0.5, turn * 0.5), off(v, 1.0, 6.0, -1.0, turn)],
                               girth=(0.5, 0.22), design="spar", step=1.5))
        webs.append({"name": f"PaddleWeb{k}", "a": f"Paddle{k}0", "b": f"Paddle{k}1", "across": 4})
    return {"feeling": "the elder: calm. Braced fans, broad paddles; it no longer needs to flee.",
            "add": add, "membranes": webs}


def seed():
    """SPACE, the seed: loneliness. Two threads hang from every fan tip and part as they fall, with wide gaps
    between them, and the little puff floats off like thistledown nobody will catch. (Flung straight out, 21 u,
    they read as the Brittlestar, 0.45 under the 0.522 bar.)"""
    add = []
    for k in range(N):
        v = vane_of[k]
        for h, turn in enumerate((-10.0, 10.0)):
            add.append(K.grown(f"Down{k}{h}", v["name"], [off(v, 1.0, 0, 0), off(v, 1.0, 3, -2.7, turn * 1.5), off(v, 1.0, 5, -5.3, turn * 3), off(v, 1.0, 6, -8, turn * 4.5)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.6 * h}))
    return {"feeling": "the seed: loneliness. Down hanging and parting from every fan; thistledown nobody catches.", "add": add}


SPEC = {
    "species": "Quill",
    "premise": "A Quill Sparrow: a bristling puff of five stubby fans round its Etherion. A flock of them sits like "
               "thistledown until a shadow falls, then bursts apart in every direction. It is for the scatter.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Passer (sparrows) and their flocks",
              "kept": ["a round fluffed body", "short rounded wings", "the sudden whirring scatter"],
              "changed": ["five stubby fans round the axis: no up", "the fluff is bristling quill barbs",
                          "the short tail hides a sting"],
              "vessel": "the Sparrow hull is a hard delta; this is a round bristling star"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": whirr(), "Charge": thistle(), "Mass": elder(), "Space": seed()},
    "possession": {"top_speed": 26.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 4.0,
                   "feel": "Light and jumpy: it starts and stops in an instant and snaps sideways. Scatter, don't race."},
}
