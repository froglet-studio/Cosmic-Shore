"""Albatross: the long-winged soarer of the murmurations, a cross of wire twice as wide as it is long that rides the
thermal-kites' rising columns and almost never beats.

THE REAL ANIMAL: a short cigar and two impossibly long, narrow, straight-ish wings bent once at the wrist; it does not
flap, it shears - a slow tilt from tip to tip as it rides the wind.
THE HYPERSEA'S: the signature (span) goes off the axis, so it appears twice: a two-fold body whose two faces are the
same, the classic soaring cross. The wing is not one woven sheet (the Ray) but a JOINTED ARM - shoulder, forearm,
hand, three chained limbs - each with its own narrow panel to a chained trailing vein, and a fringe of short
back-pointing feather barbs, so the wing stays narrow and shows its two joints.
1. A child draws: a short dash, and a very long thin line across it, bent back at both ends.
2. It moves: one slow shear, tip rising as the other falls, a wave walking down the arm from shoulder to hand.
3. Vessels: no hull is an albatross; the Manta/Ray took the broad wing, this takes the narrow one.
4. No up: the wings are already a mirrored pair round the travel axis (N=2), so nothing is lost; the stub tail and
   sting sit on the axis behind.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -19.0]], girth=(1.3, 0.45), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -19.0], [0, 0, -24.0], [0, 0, -28.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
FEATHER = {"count": 8, "length": [3.6, 1.2], "angle": 72.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.25}
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    shear = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.45, "pow": 1.6}
    arm = K.grown(f"Shoulder{k}", "Core", [P(1.2, -3.0), P(7.0, -2.2), P(13.0, -3.0), P(18.0, -4.6)], girth=(0.8, 0.45),
                  design="spar", sway=shear, barbs=dict(FEATHER, count=5, length=[3.0, 2.4]))
    fore = K.grown(f"Fore{k}", f"Shoulder{k}", [P(18.0, -4.6), P(25.0, -3.4), P(32.0, -4.0), P(37.0, -5.6)], girth=(0.5, 0.3),
                   design="spar", sway=dict(shear, phase=0.3), barbs=dict(FEATHER, count=6, length=[3.2, 2.6]))
    hand = K.grown(f"Hand{k}", f"Fore{k}", [P(37.0, -5.6), P(42.0, -6.4), P(47.0, -8.8), P(50.0, -12.5)], girth=(0.35, 0.1),
                   design="spar", sway=dict(shear, phase=0.6), barbs=dict(FEATHER, count=6, length=[3.4, 1.0]))
    sec = K.grown(f"Sec{k}", "Core", [P(1.0, -8.5), P(7.0, -8.8), P(13.0, -8.6), P(18.0, -8.4)], girth=(0.3, 0.2),
                  design="vein", sway=dict(shear, phase=0.15))
    mid = K.grown(f"Mid{k}", f"Sec{k}", [P(18.0, -8.4), P(25.0, -7.8), P(32.0, -8.2), P(37.0, -9.2)], girth=(0.25, 0.16),
                  design="vein", sway=dict(shear, phase=0.45))
    pri = K.grown(f"Pri{k}", f"Mid{k}", [P(37.0, -9.2), P(41.5, -10.2), P(45.5, -11.8), P(50.0, -12.5)], girth=(0.2, 0.06),
                  design="vein", sway=dict(shear, phase=0.75))
    limbs += [arm, fore, hand, sec, mid, pri]
    membranes += [{"name": f"Inner{k}", "a": f"Shoulder{k}", "b": f"Sec{k}", "across": 4},
                  {"name": f"Middle{k}", "a": f"Fore{k}", "b": f"Mid{k}", "across": 4},
                  {"name": f"Outer{k}", "a": f"Hand{k}", "b": f"Pri{k}", "across": 4}]
    for tag, limb, t in (("a", hand, 0.35), ("b", hand, 0.8), ("c", fore, 0.5)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 3.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -31.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Albatross",
    "premise": "A wire cross wider than any body in the sea, soaring on the thermal columns without a beat. The feeling is "
               "patience: it owns the long straight line and cannot turn.",
    "role": "omnivore",
    "symmetry": N,
    "sway_hz": 0.25,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "albatrosses, petrels, shearwaters", "kept": ["very long narrow jointed wings", "the slow tip-to-tip shear"],
              "changed": ["the wing is three chained limbs feathered by back-pointing barbs, not a sheet",
                          "two identical faces, no up"],
              "vessel": "no hull is an albatross"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 34.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "feel": "Huge and patient: it glides fast and straight, turns wide, and is slow to lose its speed."},
}
