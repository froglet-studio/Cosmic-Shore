"""Owl: the silent night-flyer of the murmurations - a round facial dish carried ahead on the axis, four broad soft
fringed wings, a stub of tail.

THE REAL ANIMAL: a round flat face (a dish), two broad rounded wings with soft comb-fringed edges, a short tail; it
flies by slow, deep, SILENT strokes and long glides.
THE HYPERSEA'S: the facial disc is the signature and goes ON the axis ahead (lead 6): four ribs flare forward from
the crystal into a shallow dish, webbed between, a radar bowl. The wing pair becomes four broad rounded paddles
(an X seen from ahead), each with a fringe of soft barbs on its trailing edge - the comb that silences the owl.
1. A child draws: a circle for a face, two big round wings, a stub tail.
2. It moves: slow deep strokes, then a long soundless glide.
3. Vessels: no hull is an owl; the dish ahead is taken by none.
4. No up: the disc is round round the axis already (it reads as an owl's face from every side); the wings repeat
   four times, broad and round so they read as soft owl wings, not a falcon's sickles.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.5, 0.6), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -15.0], [0, 0, -21.0], [0, 0, -27.0]], girth=(0.4, 0.12), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
limbs, membranes, prisms, discs = [], [], [], []
for k, a in enumerate(K.angles(N, phase=45.0)):            # the dish ribs sit between the wings
    P = lambda r, z, a=a: K.polar(r, a, z)
    rib = K.grown(f"Dish{k}", "Core", [P(1.2, -1.8), P(3.6, 0.2), P(6.0, 2.6), P(7.6, 4.6), P(7.8, 5.8)],
                  girth=(0.5, 0.2), design="rib", sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    discs.append(rib)
for k in range(N):
    membranes.append({"name": f"Face{k}", "a": f"Dish{k}", "b": f"Dish{(k + 1) % N}", "across": 5})
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    stroke = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.4, "pow": 1.6}
    lead = K.grown(f"Lead{k}", "Core", [P(1.4, -3.0), P(7.0, -2.4), P(13.0, -3.6), P(17.5, -6.5), P(18.5, -10.5)],
                   girth=(0.8, 0.2), design="spar", sway=stroke)
    trail = K.grown(f"Trail{k}", "Core", [P(1.2, -12.0), P(6.5, -14.5), P(12.0, -15.0), P(16.5, -13.5), P(18.5, -10.5)],
                    girth=(0.5, 0.15), design="rachis", sway=dict(stroke, phase=0.3),
                    barbs={"count": 7, "length": [2.2, 1.6], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.15})
    limbs += [lead, trail]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 8})
for k in range(N):
    lead, trail = limbs[2 * k], limbs[2 * k + 1]
    for tag, limb, t in (("a", lead, 0.75), ("b", trail, 0.6)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -29.0],
               "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Owl",
    "premise": "The silent one: a round listening dish ahead and broad soft wings that make no sound. The feeling is "
               "being watched in the dark.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.45,
    "lead": 6.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "owls (barn owl, tawny owl)", "kept": ["the round facial disc", "broad rounded wings",
                                                             "the soft comb-fringed trailing edge", "slow silent strokes"],
              "changed": ["the wing pair becomes four", "the face is a dish of four ribs round the axis"],
              "vessel": "no hull is an owl"},
    "spindles": [core] + discs + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 24.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.9,
                   "feel": "Slow, soft and soundless: it glides on and on, and its dish reaches far ahead."},
}
