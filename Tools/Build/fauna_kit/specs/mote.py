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
    "possession": {"top_speed": 30.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.5, "speed_ease": 4.0,
                   "for": "slalom",
                   "feel": "Small and twitchy: it snaps to speed and turns on a coin. Dart, flick, and vanish into the ball."},
}
