"""Egret (heron-like): the long, slow wader of the murmurations - a dagger bill on the axis ahead, a neck folded back in a double
S, two great arched wings, and long legs trailing far behind.

THE REAL ANIMAL: a dagger bill, a neck folded into an S against the shoulders, broad arched wings, and two thin legs
trailing straight out behind; it flies by slow, deep, heavy strokes.
THE HYPERSEA'S: the crystal is the head; the bill is a straight dagger ON the axis ahead (lead). The folded S neck
cannot lie on the axis, so it is TWO mirrored S-curves (a caduceus) from the head back to the shoulders - the
repetition is the design. Two broad arched wings; and the legs, the heron's other signature, trail far behind as
two parallel straight lines, each ending in a sting (the feet).
1. A child draws: a dagger, a squiggle neck, two big arched wings, two sticks trailing behind.
2. It moves: slow deep wingbeats, legs dead straight.
3. Vessels: no hull is a heron.
4. No up: bill and spine are on the axis; the S neck and the legs become mirrored pairs (N = 2), which still reads
   as a neck folded back and a pair of trailing legs.
SILHOUETTE FIX (2026-12-06): the outline read as the Jewel Wasp hull (0.31). The wings were in the SAME plane as the
neck and legs (both loops used angles' default phase 90); the wings now lie at phase 0, so the S-neck and legs truly
fold in the plane between them as designed. The wings arch back to a chevron (tips z -27), the S-neck swings wider
(6 out), the bill is longer (lead 11.2) and the legs trail slightly apart (8.8 out at z -45).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -24.0]], girth=(0.9, 0.4), design="core")
bill = K.grown("Bill", "Core", [[0, 0, -1.4], [0, 0, 3.0], [0, 0, 7.2], [0, 0, 11.2]], girth=(0.6, 0.12), design="spar")
limbs, membranes, prisms, necks, shanks = [], [], [], [], []
for k, a in enumerate(K.angles(N, phase=90.0)):            # the neck folds in the plane between the wings
    P = lambda r, z, a=a: K.polar(r, a, z)
    neck = K.grown(f"Fold{k}", "Core", [P(0.9, -2.0), P(6.0, -4.5), P(1.4, -7.5), P(5.5, -10.5), P(0.9, -12.5)],
                   girth=(0.7, 0.4), design="rib", sway={"dir": "radial", "amp": 0.4, "waves": 0.5})
    necks.append(neck)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    stroke = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.35, "pow": 1.5}
    lead = K.grown(f"Lead{k}", "Core", [P(1.0, -12.0), P(9.0, -10.5), P(18.0, -13.0), P(25.0, -19.0), P(29.0, -27.0)],
                   girth=(0.8, 0.15), design="spar", sway=stroke)
    trail = K.grown(f"Trail{k}", "Core", [P(1.0, -20.0), P(8.0, -25.0), P(16.0, -28.0), P(23.0, -29.5), P(29.0, -27.0)],
                    girth=(0.5, 0.12), design="rachis", sway=dict(stroke, phase=0.3),
                    barbs={"count": 8, "length": [2.6, 1.8], "angle": 65.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.25})
    limbs += [lead, trail]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 8})
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    shank = K.grown(f"Shank{k}", "Core", [P(0.8, -23.0), P(2.8, -28.0), P(5.0, -34.0), P(7.2, -40.0), P(8.8, -45.0)],
                    girth=(0.35, 0.12), design="vein", sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    shanks.append(shank)
for k in range(N):
    lead, trail = limbs[2 * k], limbs[2 * k + 1]
    for tag, limb, t in (("a", lead, 0.8), ("b", trail, 0.65)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=90.0)):
    prisms.append({"name": f"Sting{k}", "spindle": f"Shank{k}", "kind": "danger", "role": "stinger",
                   "at": K.polar(9.0, a, -47.0), "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Egret",
    "premise": "The long one: a dagger ahead, a folded neck, slow great wings and legs trailing far behind. The feeling "
               "is patience in motion.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.35,
    "lead": 11.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "herons, egrets, bitterns", "kept": ["the dagger bill", "the neck folded in an S",
                                                           "broad arched wings", "legs trailing straight behind"],
              "changed": ["the S neck becomes two mirrored S-curves round the axis", "the feet carry the stings"],
              "vessel": "no hull is a heron"},
    "spindles": [core, bill] + necks + limbs + shanks,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 26.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "feel": "Slow and long: deep beats, a wide turn, and a bill that reaches far ahead to spear."},
}
