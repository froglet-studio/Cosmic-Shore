"""Duskbat (bat-like): a dusk roost-flyer of the murmuration, a membrane hand round a crystal.

THE REAL ANIMAL: a child draws a small body and two scalloped wings, each a fan of long finger bones with skin
stretched between them; it flies with a deep, flickering downstroke, jinking.
THE HYPERSEA'S: STEP 1 answers.
1. Child draws: a small body, two scalloped fans of finger-ribs, a short tail.
2. Moves: a deep flickering beat from the wrist, the fingers flexing a beat apart.
3. Vessel: no hull is a bat; it is not the Manta's diamond nor the Ray's two-edge sheet.
4. No up: a bat is already two-fold and flat-faced; its two hands are the N=2 copies, so it rolls with no top or
   bottom. The signature (finger ribs fanning from a wrist, skin scalloped between them) lies off-axis and is simply
   mirrored; the short tail and its sting go on the axis.
PLAN: a FINGERED FAN - an arm out to a wrist, three finger ribs fanning from the wrist, a hem rib from the core, and a
separate membrane in each gap between ribs (scalloped, not one sheet between two edges like the Ray).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.2, 0.45), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -12.0], [0, 0, -16.0], [0, 0, -20.0]], girth=(0.3, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.8, "pow": 1.6}
    arm = K.grown(f"Arm{k}", "Core", [P(1.1, -2.6), P(4.5, -1.4), P(8.0, -1.8), P(10.5, -3.0)],
                  girth=(0.7, 0.35), design="spar", sway=dict(beat, amp=2.0))
    w = P(10.5, -3.0)
    f0 = K.grown(f"Finger{k}0", f"Arm{k}", [w, P(15.0, -2.0), P(20.0, -3.5), P(24.0, -6.5)],
                 girth=(0.4, 0.1), design="spar", sway=dict(beat, phase=0.2))
    f1 = K.grown(f"Finger{k}1", f"Arm{k}", [w, P(14.0, -6.0), P(18.0, -10.5), P(21.0, -14.5)],
                 girth=(0.35, 0.1), design="spar", sway=dict(beat, phase=0.4))
    f2 = K.grown(f"Finger{k}2", f"Arm{k}", [w, P(12.0, -8.0), P(13.5, -13.5), P(14.0, -18.5)],
                 girth=(0.32, 0.1), design="spar", sway=dict(beat, phase=0.6))
    hem = K.grown(f"Hem{k}", "Core", [P(1.0, -10.0), P(4.0, -13.0), P(8.0, -16.0), P(12.5, -18.0)],
                  girth=(0.3, 0.1), design="vein", sway=dict(beat, amp=3.0, phase=0.8))
    limbs += [arm, f0, f1, f2, hem]
    membranes += [{"name": f"Skin{k}a", "a": f"Finger{k}0", "b": f"Finger{k}1", "across": 6},
                  {"name": f"Skin{k}b", "a": f"Finger{k}1", "b": f"Finger{k}2", "across": 5},
                  {"name": f"Skin{k}c", "a": f"Arm{k}", "b": f"Hem{k}", "across": 6}]
    for tag, limb, t in (("a", f0, 0.75), ("b", f1, 0.8), ("c", f2, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.0, 2.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -23.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Duskbat",
    "premise": "A dusk flyer of the roost flocks: two hands of finger-ribs with skin scalloped between them, flickering "
               "round a small crystal. Hundreds pour out at once and jink through each other.",
    "role": "omnivore",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "bats (Chiroptera)", "kept": ["finger-ribbed membrane wings", "scalloped trailing edge", "flickering beat"],
              "changed": ["no head or ears: the crystal leads", "two-fold, no up: it rolls"],
              "vessel": "no hull is a bat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 8.0,
                   "feel": "Nimble and jinking: it answers the sticks fast and flickers through a flock."},
}
