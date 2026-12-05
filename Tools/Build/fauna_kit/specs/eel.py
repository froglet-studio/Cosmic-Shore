"""Eel (Feint Eel): a long ribbon of a body that swims in one S-wave and splits a school with a feint.

THE REAL ANIMAL: a child draws an eel as one long wavy line with a fin running all along it and a little pair of fins
behind the head. It moves as an S-wave passing from nose to tail through the whole body.
THE HYPERSEA'S: 1. Draw: a long spine, a fin ribbon the whole length, two small pectoral vanes, a pointed tail.
2. Move: the whole body carries ONE travelling S-wave (every limb sways the same way, in phase down its length).
3. Vessel: no hull is a long ribbon; the Marlin took the straight lance, so this takes the wave. 4. No up: the eel's
fins (dorsal above, anal below) already come as a mirrored pair, so N=2 keeps the animal exactly: a flat ribbon with a
fin on each face, the wave lying across it. The signature shape, the long line, stays on the axis.
Plan: a RIBBON - a long axial spine with a fin edge running its full length on each face, webbed to it (no existing plan).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
WAVE = {"dir": [1, 0, 0], "amp": 4.5, "waves": 1.5, "pow": 1.3}      # the one S-wave, lying across the fins

spine = K.grown("Spine", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -42.0], [0, 0, -54.0]],
                girth=(1.4, 0.4), design="core", sway=WAVE)
tail = K.grown("Tail", "Spine", [[0, 0, -54.0], [0, 0, -58.0], [0, 0, -62.0], [0, 0, -65.0]], girth=(0.35, 0.1),
               design="whip", sway=dict(WAVE, amp=5.5, phase=0.5))
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the fin runs out as a frozen S: it swings across the ribbon's plane (T, the side) as it scallops out and in
    T = lambda r, w, z, a=a: [round(r * math.cos(a) - w * math.sin(a), 6), round(r * math.sin(a) + w * math.cos(a), 6), round(z, 6)]
    fin = K.grown(f"Fin{k}", "Spine", [P(0.0, -6.0), T(10.0, 20.0, -14.0), T(30.0, 4.0, -23.0), T(12.0, -22.0, -32.0), T(32.0, -4.0, -41.0), T(14.0, 20.0, -50.0), T(4.0, 6.0, -57.0)],
                  girth=(0.45, 0.15), design="frond", sway=dict(WAVE, phase=0.05))
    keel = K.grown(f"Keel{k}", "Spine", [P(0.0, -6.5), T(8.0, 17.0, -14.5), T(26.0, 3.5, -23.5), T(10.0, -19.0, -32.5), T(28.0, -3.5, -41.5), T(11.0, 17.0, -50.0), T(3.0, 5.0, -56.5)],
                   girth=(0.3, 0.12), design="vein", sway=WAVE)
    limbs += [fin, keel]
    for t in (0.45, 0.65, 0.85):
        at, axis = K.along(fin, t)
        prisms.append({"name": f"Plate{k}_{int(t * 100)}", "spindle": f"Fin{k}", "kind": "health", "at": at,
                       "size": [0.5, 1.4, 3.5], "axis": axis})
# the pectoral vanes: a small pair behind the head, turned a quarter round from the fins (the feint's hands)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    vane = K.grown(f"Vane{k}", "Spine", [P(0.0, -5.0), P(5.0, -5.5), P(10.0, -8.5), P(12.0, -13.5)],
                   girth=(0.45, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 1.5, "waves": 0.5})
    limbs.append(vane)
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -68.0],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})
membranes = [{"name": f"Ribbon{k}", "a": f"Fin{k}", "b": f"Keel{k}", "across": 4} for k in range(N)]

SPEC = {
    "species": "Eel",
    "premise": "A Feint Eel: a long ribbon grown round its Etherion, a fin on each face the whole length, one S-wave "
               "running through it. It is for the hunt that breaks a school: the feint, then the cut.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "moray and conger eels, ribbon eels", "kept": ["the long line and full-length fin", "the S-wave"],
              "changed": ["the dorsal and anal fins are one mirrored pair round the axis"],
              "vessel": "no hull is a ribbon; the Marlin took the straight lance"},
    "spindles": [spine] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.6,
                   "feel": "A long body that wants to wave: build speed, then lash across the school and cut."},
}
