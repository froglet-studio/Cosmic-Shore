"""The Shoal Mote: a celestial bait-ball fish. A tiny closed cage of hoops with a starred tail, made to be one of many.

THE REAL ANIMAL (herring, sardine, anchovy in a bait ball): a child draws a TEARDROP with a FORKED TAIL, and draws
hundreds of them. It moves in quick darting flicks, turning all at once with its neighbours.
THE HYPERSEA'S:
1. What a child draws: a fat teardrop and a V of a tail.
2. How it moves: a quick tail flick, the whole small body darting and snapping round.
3. The vessel: no hull is a small fish; the nearest small bodies are open fans and darts, so the Mote is CLOSED.
4. With no up: the teardrop is made of four hoop ribs that leave the crystal and close back onto the axis, so from
   every side it is the same oval (a fish is already round in section). The fork of the tail cannot sit on the axis,
   so it is repeated: four short swept vanes star the tail root, and from any side two of them draw the V.
Plan: a CLOSED CAGE (hoops that return to the axis, woven skin between them) and a starred fork. No other spec closes
its limbs back onto its own axis.
"""
import os
import math
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
HZ = 1.6                   # a small fish's quick beat

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -16.0], [0, 0, -21.0]], girth=(1.1, 0.35), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -21.0], [0, 0, -25.0], [0, 0, -29.0], [0, 0, -31.0]], girth=(0.3, 0.08),
               design="whip", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 1.0})
hoops, vanes, prisms, membranes = [], [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # a hoop: out from beside the crystal, swelling to the teardrop's widest, and closing back onto the axis
    hoop = K.grown(f"Hoop{k}", "Core", [P(1.4, -2.2), P(8.6, -5.0), P(11.4, -10.0), P(8.8, -15.5), P(1.2, -20.5)],
                   girth=(0.55, 0.2), design="rib", sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
    hoops.append(hoop)
    at, axis = K.along(hoop, 0.48)
    prisms.append({"name": f"Scale{k}", "spindle": f"Hoop{k}", "kind": "health", "at": at, "size": [0.5, 1.8, 4.2], "axis": axis})
    # the fork: one swept vane of the starred tail, flicking
    vane = K.grown(f"Fork{k}", "Core", [P(0.6, -20.5), P(4.0, -22.0), P(14.0, -25.0), P(26.0, -29.0)],
                   girth=(0.45, 0.12), design="frond", sway={"dir": "tangent", "amp": 1.8, "waves": 0.8})
    vanes.append(vane)
for k in range(N):
    if k % 2 == 0:          # skin on alternate quarters: a lit scale, then an open one, so the cage still reads
        membranes.append({"name": f"Skin{k}", "a": f"Hoop{k}", "b": f"Hoop{(k + 1) % N}", "across": 5})
    else:                   # and the fin of the fork on the open quarters, so the tail is a lit fan
        membranes.append({"name": f"Fin{k}", "a": f"Fork{k}", "b": f"Fork{(k + 1) % N}", "across": 4})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -34.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Mote's own anatomy for each element, on the one closed cage ----
hoop_of = [K.find(hoops, f"Hoop{k}") for k in range(N)]
fork_of = [K.find(vanes, f"Fork{k}") for k in range(N)]


def flash():
    """TIME, the flash: joy. A streamer flies from each hoop's widest point and swirls back into the gap between the
    forks, so the little fish draws a pinwheel as it darts. Nothing else: a Time body is the base body going faster.
    (Flung wide, 30 u and more, they read as the Clawfish; kept close and swirled they clear it.)"""
    add = []
    for k, a in enumerate(K.angles(N)):
        r, z = K.rz(K.along(hoop_of[k], 0.5)[0])
        Q = lambda rr, zz, turn, a=a: K.polar(rr, a + math.radians(turn), zz)
        add.append(K.grown(f"Streak{k}", hoop_of[k]["name"], [Q(r, z, 0), Q(r + 2.0, z - 6.0, 14), Q(r + 4.0, z - 12.0, 28), Q(r + 6.0, z - 17.0, 39), Q(r + 8.0, z - 21.0, 45)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the flash: joy. It darts and its streamers swirl a pinwheel behind it.", "add": add}


def needle():
    """CHARGE, the needle: beauty with a bite. From each fork tip a long claw curls forward into the gap between the
    forks (21 u), so the starred tail closes round the fish like a trap; thorns stand out along every hoop.
    (A spur hooked forward from the hoops read as the Manta, 0.50 under the 0.522 bar; from the fork tips it is 0.55.)"""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        r, z = K.rz(K.along(fork_of[k], 1.0)[0])
        Q = lambda dr, dz, turn, a=a: K.polar(r + dr, a + math.radians(turn), z + dz)     # turn: degrees toward the gap
        add.append(K.grown(f"Spur{k}", fork_of[k]["name"], [Q(0, 0, 0), Q(5, 4, 20), Q(8, 10, 35), Q(8, 16, 45), Q(6, 21, 45)],
                           girth=(0.4, 0.05), design="spar", barbs=False))
        change[f"Hoop{k}"] = {"barbs": {"count": 10, "length": [2.2, 0.8], "angle": 60.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.8}}
    return {"feeling": "the needle: beauty with a bite. Spurs hooked forward, thorned hoops; do not touch.",
            "add": add, "change": change}


def elder():
    """MASS, the elder: calm. A ring of braces binds the four hoops at their widest, and a broad short ruff fans out
    round the crystal like an old fish's gill plates. It is armoured and unhurried."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        p = K.along(hoop_of[k], 0.5)[0]
        q = K.along(hoop_of[(k + 1) % N], 0.5)[0]
        mid = [(p[0] + q[0]) * 0.62, (p[1] + q[1]) * 0.62, (p[2] + q[2]) / 2]
        brace = K.grown(f"Brace{k}", hoop_of[k]["name"], [p, mid, q], girth=(0.34, 0.24), design="rib", step=2.0)
        brace["to_limb"] = hoop_of[(k + 1) % N]["name"]
        add.append(brace)
        r, z = K.rz(K.along(hoop_of[k], 0.15)[0])
        for h, turn in enumerate((-24.0, 24.0)):
            Q = lambda rr, zz, a=a, turn=turn: K.polar(rr, a + math.radians(turn * min(1.0, (rr - r) / 8.0 + 0.2)), zz)
            add.append(K.grown(f"Ruff{k}{h}", hoop_of[k]["name"], [K.polar(r, a, z), Q(r + 6.0, z - 1.5), Q(r + 12.0, z - 3.0), Q(r + 15.0, z - 4.5)],
                               girth=(0.5, 0.2), design="spar", step=1.5))
        webs.append({"name": f"RuffWeb{k}", "a": f"Ruff{k}0", "b": f"Ruff{k}1", "across": 5})
    return {"feeling": "the elder: calm. Braced at its widest, ruffed like an old fish; slow.",
            "add": add, "membranes": webs}


def mist():
    """SPACE, the mist: loneliness. Long threads drift out from every fork tip, far wider than the little body, with
    gaps between them, so it hangs in the dark like a seed head."""
    add = []
    for k, a in enumerate(K.angles(N)):
        r, z = K.rz(K.along(fork_of[k], 1.0)[0])
        for h, turn in enumerate((-14.0, 14.0)):
            Q = lambda rr, zz, a=a, turn=turn: K.polar(rr, a + math.radians(turn * (rr - r) / 30.0), zz)
            add.append(K.grown(f"Thread{k}{h}", fork_of[k]["name"], [K.polar(r, a, z), Q(r + 10.0, z - 0.6), Q(r + 20.0, z - 1.4), Q(r + 30.0, z - 2.2)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.2, "pow": 1.2, "phase": 0.6 * h}))
    return {"feeling": "the mist: loneliness. Threads drifting wide from its tail; a seed head in the dark.", "add": add}


SPEC = {
    "species": "Mote",
    "premise": "The Shoal Mote: a tiny closed teardrop of four hoops with a starred fork of a tail, grown round its "
               "Etherion to be one of hundreds. It is for the bait ball: a glittering mass that turns all at once.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": HZ,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "clupeids (herring, sardine, anchovy) in a bait ball",
              "kept": ["the teardrop", "the forked tail", "the darting flick", "small and many"],
              "changed": ["four hoops close the body: no up", "the fork is starred four ways"],
              "vessel": "no hull is a small fish; the Mote is a closed cage, not an open fan or dart"},
    "spindles": [core] + hoops + vanes + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": flash(), "Charge": needle(), "Mass": elder(), "Space": mist()},
    "possession": {"top_speed": 30.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.5, "speed_ease": 4.0,
                   "for": "slalom",
                   "feel": "Small and twitchy: it snaps to speed and turns on a coin. Dart, flick, and vanish into the ball."},
}
