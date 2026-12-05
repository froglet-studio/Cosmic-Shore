"""Skua: the Glint Skua, a heavy hooked pirate that hunts in pairs and corners its prey.

THE REAL ANIMAL: a child draws a stout dark body, broad angled wings with a bright flash, and a big hooked beak. It
moves in hard, heavy wingbeats and sudden chases, two birds cutting the prey off from both sides.
THE HYPERSEA'S:
1. A child would draw: a hooked beak, broad crooked wings, a stout wedge tail.
2. It moves: heavy, driving strokes; a sharp cut across the prey's path.
3. No hull is a hooked crown; the vessels' prows are blunt or flat.
4. No up: the BEAK goes on the axis ahead as three hooks curling in to a point; the broad crooked wings repeat three
   times, each a heavy sickle spar bent out at the wrist and hooked back in at the tip with a sheet to a short hind
   spar; the wedge tail stays on the axis with the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.7, 0.7), design="core")
tail = K.grown("Wedge", "Core", [[0, 0, -15.0], [0, 0, -22.0], [0, 0, -29.0], [0, 0, -35.0]], girth=(0.7, 0.2),
               design="rachis",
               barbs={"count": 12, "length": [5.0, 2.0], "angle": 40.0, "sides": 2, "dir": "tangent", "flutter": 0.15},
               sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.6})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 1.0471975511965976, z)
    hook = K.grown(f"Hook{k}", None, [Q(1.9, 0.0), Q(3.8, 2.5), Q(3.4, 5.5), Q(1.2, 7.5), Q(0.4, 6.0)],
                   girth=(0.9, 0.25), design="spar")
    sickle = K.grown(f"Sickle{k}", None, [P(2.0, -1.5), P(10.0, -3.0), P(20.0, -9.0), P(27.0, -6.0), P(30.0, -1.0)],
                     girth=(1.0, 0.3), design="spar",
                     barbs={"count": 8, "length": [3.0, 1.5], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.1},
                     sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.5})
    hind = K.grown(f"Brace{k}", f"Sickle{k}", [P(3.0, -1.7), P(6.0, -8.0), P(12.0, -13.0), P(18.0, -12.0), P(20.5, -9.5)],
                   girth=(0.7, 0.2), design="spar", sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.5})
    limbs += [hook, sickle, hind]
    webs.append({"name": f"Vane{k}", "a": f"Sickle{k}", "b": f"Brace{k}", "across": 6})
    for limb, t, nm, sz in ((sickle, 0.85, "TalonPlate", [0.8, 2.0, 4.0]), (hind, 0.75, "BracePlate", [0.7, 1.6, 3.0])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wedge", "kind": "danger", "role": "stinger", "at": [0, 0, -37.0],
               "size": [0.7, 0.7, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Skua",
    "premise": "The Glint Skua: a heavy pirate grown round its Etherion, a crown of three hooks ahead and three broad "
               "crooked sickle vanes. It hunts in pairs, one driving, one cutting across, and rams what it corners.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.55,
    "lead": 8.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "great skua (Stercorarius skua), jaegers", "kept": ["hooked beak", "broad crooked wings", "piracy in pairs"],
              "changed": ["beak as three closing hooks", "wings three-fold sickles round the axis"],
              "vessel": "no hull is a hooked crown"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 32.0, "mouth_reach": 40.0, "attack": "lunge", "turn_rate": 6.0, "speed_ease": 3.0,
                   "feel": "Heavy and driving: hard acceleration, sharp cuts. Work with a partner to pin the tern, then lunge."},
}
