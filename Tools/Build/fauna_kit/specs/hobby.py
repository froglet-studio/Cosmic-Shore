"""Hobby (kestrel-like): the hovering hunter of the murmurations - three sickle wings beating round a fanned tail, the shape the
predator-response flocks split and fountain away from.

THE REAL ANIMAL: two pointed sickle wings, a long tail fanned open, a hooked point in front; it HOVERS - wings
beating fast and shallow while the head hangs dead still - then stoops.
THE HYPERSEA'S: with no up the one pair of sickles becomes THREE, a beating triskelion (it hovers by the same quick
shallow beat), and the fanned tail - the thing that says kestrel at a glance - goes on the axis behind as a true
cone-fan of three rays with webs between them, spread like the bird's tail braking into a hover. The hooked beak
becomes three short hooks curling forward round the crystal (lead 2.5).
1. A child draws: a T of two pointed wings, a fan for a tail, a hook for a face.
2. It moves: a fast shallow flicker at the wingtips while the body holds still, then a dive.
3. Vessels: no hull is a kestrel; the Sparrow took the delta, this takes the sickle and the fan.
4. No up: the sickles repeat three times (the repetition is the design: a hovering pinwheel of blades); the fan
   is round the axis, so a cone, which reads as a spread tail from every side.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -14.0]], girth=(1.2, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -14.0], [0, 0, -22.0], [0, 0, -30.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, membranes, prisms = [], [], []
fans = []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flicker = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.6, "pow": 2.2}
    lead = K.grown(f"Lead{k}", "Core", [P(1.2, -2.4), P(8.0, -1.4), P(15.0, -3.6), P(20.0, -8.5), P(22.0, -14.0)],
                   girth=(0.7, 0.12), design="spar", sway=flicker)
    trail = K.grown(f"Trail{k}", "Core", [P(1.0, -8.0), P(7.0, -9.4), P(13.0, -10.2), P(18.5, -12.0), P(22.0, -14.0)],
                    girth=(0.4, 0.1), design="vein", sway=dict(flicker, phase=0.5))
    hook = K.grown(f"Hook{k}", "Core", [P(1.3, -1.7), P(2.6, 0.4), P(2.4, 1.8), P(1.4, 2.4)], girth=(0.45, 0.12), design="spar")
    limbs += [lead, trail, hook]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 7})
for k, a in enumerate(K.angles(N, phase=90.0 + 60.0)):     # the fan rays sit in the gaps between the wings
    P = lambda r, z, a=a: K.polar(r, a, z)
    fan = K.grown(f"Fan{k}", "Core", [P(0.8, -13.0), P(3.2, -17.0), P(6.0, -21.5), P(8.6, -25.0)], girth=(0.4, 0.12),
                  design="rachis", sway={"dir": "radial", "amp": 0.8, "waves": 0.5},
                  barbs={"count": 7, "length": [2.0, 1.4], "angle": 60.0, "sides": 2, "dir": "tangent", "flutter": 0.3})
    fans.append(fan)
for k in range(N):
    membranes.append({"name": f"FanWeb{k}", "a": f"Fan{k}", "b": f"Fan{(k + 1) % N}", "across": 5})
for k in range(N):
    lead, trail = limbs[3 * k], limbs[3 * k + 1]
    for tag, limb, t in (("a", lead, 0.75), ("b", trail, 0.7)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Hobby",
    "premise": "The raptor the murmurations break around: it hangs still on flickering sickles, then stoops. The feeling "
               "is the held breath before the drop.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.4,
    "lead": 2.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "kestrels, falcons, hovering raptors", "kept": ["pointed sickle wings", "the fanned tail", "the hooked beak",
                                                                         "the fast shallow hover-beat"],
              "changed": ["the wing pair becomes three sickles round the axis", "the tail is a cone-fan, the beak three hooks"],
              "vessel": "no hull is a kestrel"},
    "spindles": [core] + limbs + fans + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 2.2, "kick": 2.0, "glide": 0.45, "glide_turn": 10.0},
                   "feel": "Hang, aim, stoop: it holds nearly still between bursts, turning sharply in the hang, then drops."},
}
