"""Twin Harrier: a low quartering glider whose two cranked pinions end in hooked pincers that close on prey.

THE REAL ANIMAL (a harrier hawk, hunting in pairs): a child draws long raised wings in a shallow V and a long tail,
gliding low and tilting, then dropping onto prey. Pairs hunt together, one flushing, one striking.
THE HYPERSEA'S: (1) shapes: two long cranked pinions, a hooked pincer at each tip, a long tail. (2) motion: a slow
tilting quarter, then the pincers snap. (3) no vessel is a harrier. (4) no up: N = 2, so the bird's pair of wings is
the body's two faces; the pair-hunting is the body itself: the two pinion tips hook inward and forward so the outline
is a wide open pincer, a C with its mouth ahead of the crystal.
PLAN: CRANKED PINCER. A spar out to an elbow, a long pinion swept back from the elbow, and a hook curling forward and
inward off the elbow (the jaw), with a narrow vane between pinion and a short trailing strake; not a ray's wing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0]], girth=(1.4, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -15.0], [0, 0, -25.0], [0, 0, -36.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.5})
limbs, membranes, prisms = [], [], []
tilt = {"dir": [0, 0, 1], "amp": 2.5, "waves": 0.3, "pow": 1.2}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
    arm = K.grown(f"Arm{k}", "Core", [P(1.2, -4.0), P(7.0, -3.0), P(13.0, -4.5), P(18.0, -6.0)], girth=(0.8, 0.45), design="spar", sway=tilt)
    pinion = K.grown(f"Pinion{k}", f"Arm{k}", [P(18.0, -6.0), Q(25.0, 0.10, -9.0), Q(32.0, 0.18, -14.0), Q(36.0, 0.22, -21.0)],
                     girth=(0.5, 0.14), design="spar", sway=dict(tilt, phase=0.2))
    strake = K.grown(f"Strake{k}", f"Arm{k}", [P(14.0, -5.0), Q(17.0, 0.05, -11.0), Q(21.0, 0.10, -17.0), Q(24.0, 0.14, -24.0)],
                     girth=(0.4, 0.12), design="spar", sway=dict(tilt, phase=0.35))
    hook = K.grown(f"Hook{k}", f"Arm{k}", [P(18.0, -6.0), Q(25.0, -0.10, -3.5), Q(27.0, -0.25, -0.5), Q(23.0, -0.42, 0.0)],
                   girth=(0.55, 0.15), design="spar", sway={"dir": "tangent", "amp": 1.5, "waves": 0.4})
    limbs += [arm, pinion, strake, hook]
    membranes.append({"name": f"Vane{k}", "a": f"Pinion{k}", "b": f"Strake{k}", "across": 5})
    for limb, t, size in [(pinion, 0.75, [0.5, 1.6, 3.2]), (strake, 0.7, [0.5, 1.4, 2.8]), (hook, 0.25, [0.5, 1.4, 2.4])]:
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{limb['name']}Plate", "spindle": limb["name"], "kind": "health", "at": at, "size": size, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -39.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Twin Harrier",
    "premise": "A low quartering glider on two cranked pinions, each tip hooked into a pincer: its outline is a jaw. "
               "It is for the patience of the hunt and the snap at the end of it.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Circus (harriers)", "kept": ["long raised wings in a shallow V", "low quartering glide", "a pair that hunts together"],
              "changed": ["the wingtips hook forward into a pincer", "the pair is the two faces of one body"],
              "vessel": "no hull is a harrier"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 32.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.5, "speed_ease": 0.9,
                   "feel": "It glides low and slow to answer, then the two hooks snap shut on whatever it quartered."},
}
