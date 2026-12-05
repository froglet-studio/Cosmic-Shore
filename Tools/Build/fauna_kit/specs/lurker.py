"""Lurker (Sand Lurker): an ambusher that camps a food patch inside a ring of snapping arms.

THE REAL ANIMAL: an antlion in its pit / a trapdoor spider at its door - a squat body sunk in a cone, a ring of hooked
jaws open round the rim, perfectly still until something steps in, then a snap.
THE HYPERSEA'S: the pit is a shallow woven funnel opening forward round the crystal (eight rim ribs, a web between
each pair); from the rim six long arms stand OUT and hook forward and inward like jaws held open. The squat body
behind is short, with a stub tail carrying the sting. Six arms grow from one hub (the Pit), so it whips: the jaws snap.
A child draws: a cup, a crown of hooks round it, a stub.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 6
pit = K.grown("Pit", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0], [0, 0, -11.0]], girth=(1.6, 0.7), design="core")
tail = K.grown("Stub", "Pit", [[0, 0, -11.0], [0, 0, -15.0], [0, 0, -19.0], [0, 0, -23.0]], girth=(0.5, 0.12), design="whip",
               sway={"dir": "radial", "amp": 1.0, "waves": 0.8})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", None, [P(1.0, 1.0), P(6.0, 1.8), P(11.0, 1.2), P(15.0, -0.8), P(17.0, -3.0)],
                  girth=(0.35, 0.18), design="rib", section=2, sway={"dir": "radial", "amp": 0.6, "waves": 0.3})
    limbs.append(rim)
    membranes.append({"name": f"Funnel{k}", "a": f"Rim{k}", "b": f"Rim{(k + 1) % N}", "across": 5})
for k, a in enumerate(K.angles(N, phase=30.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    arm = K.grown(f"Jaw{k}", "Pit", [P(1.2, -5.0), P(14.0, -7.0), P(28.0, -12.0), P(38.0, -9.0), P(40.0, -2.0), P(34.0, 0.0)],
                  girth=(0.75, 0.15), design="spar",
                  barbs={"count": 8, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.2},
                  sway={"dir": "radial", "amp": 1.5, "waves": 0.5, "pow": 1.6})
    limbs.append(arm)
    at, axis = K.along(arm, 0.45)
    prisms.append({"name": f"Jaw{k}Plate", "spindle": f"Jaw{k}", "kind": "health", "at": at, "size": [0.6, 2.0, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Stub", "kind": "danger", "role": "stinger", "at": [0, 0, -26.0],
               "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Lurker",
    "premise": "A Sand Lurker: it sinks a woven pit at a food patch and waits inside a crown of six hooked jaws, still "
               "until something grazes too close, then they snap shut. It is for dread: the patch you want is the trap.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "antlion larvae, trapdoor spiders", "kept": ["a pit or door it camps", "a ring of hooked jaws held open", "stillness, then a snap"],
              "changed": ["the pit is a woven funnel round the crystal", "six jaws round the axis (no up)", "the stub tail is the sting"],
              "vessel": "no hull is an antlion"},
    "spindles": [pit] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 19.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 21.0, "aim_cone": 120.0,
                   "feel": "It barely moves: camp a patch, let prey drift into the ring, and the six jaws snap on anything in a wide cone ahead."},
}
