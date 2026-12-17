"""Crane: the V-formation migrant of the murmurations - a long neck pushed ahead of the heart, two long legs trailing
straight behind, and a broad rectangular wing whose tip splays into separate fingers.

THE REAL ANIMAL: a stretched line (neck - body - legs) longer than anything else in the flock, crossed by broad
slow-beating wings that end in five spread primary feathers like fingers.
THE HYPERSEA'S: the neck and legs are the signature and both go ON the axis (neck ahead through "lead", the two legs as
a close mirrored pair behind, each ending in a sting). The wing is broad (wide chord, a woven panel spar to vein) and
its hand ends in four separate finger limbs fanned from the spar's tip - the slotted wingtip.
1. A child draws: a long straight line, a broad plank across it, and fingers spread at the plank's ends.
2. It moves: a slow deep beat, the fingers lagging and flexing behind it.
3. Vessels: no hull is a crane; this is a long line with a plank, not a delta or a cross.
4. No up: wings are a mirrored pair (N=2); neck forward and legs behind are on the axis, so it still reads.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
neck = K.grown("Neck", None, [[0, 0, 1.6], [0, 0, 5.0], [0, 0, 8.0], [0, 0, 10.5]], girth=(0.7, 0.2), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -17.0]], girth=(1.3, 0.5), design="core")
beat = {"dir": [0, 1, 0], "amp": 3.5, "waves": 0.4, "pow": 1.5}
limbs, membranes, prisms, legs = [], [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    spar = K.grown(f"Spar{k}", "Core", [P(1.2, -3.0), P(10.0, -2.0), P(20.0, -2.6), P(30.0, -3.8)], girth=(0.8, 0.35),
                   design="spar", sway=beat)
    vein = K.grown(f"Vein{k}", "Core", [P(1.2, -10.0), P(10.0, -11.5), P(20.0, -11.8), P(28.0, -10.5)], girth=(0.35, 0.15),
                   design="vein", sway=dict(beat, phase=0.15))
    limbs += [spar, vein]
    membranes.append({"name": f"Panel{k}", "a": f"Spar{k}", "b": f"Vein{k}", "across": 6})
    for j, (dz, rr) in enumerate(((-1.0, 41.0), (-4.5, 42.0), (-8.0, 40.0), (-11.0, 36.0))):
        limbs.append(K.grown(f"Finger{k}{j}", f"Spar{k}", [P(30.0, -3.8), P(33.5, -3.8 + dz * 0.3), P(37.0, -3.8 + dz * 0.7),
                                                          P(rr, -3.8 + dz)], girth=(0.3, 0.08), design="spar",
                             sway=dict(beat, phase=0.35 + 0.08 * j)))
    leg = K.grown(f"Shank{k}", "Core", [P(0.8, -16.0), P(1.6, -22.0), P(1.4, -30.0), P(1.6, -38.0), P(1.6, -43.0)],
                  girth=(0.35, 0.1), design="vein", sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
    legs.append(leg)
    for tag, limb, t in (("a", spar, 0.85), ("b", vein, 0.75), ("c", vein, 0.4)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Shank{k}", "kind": "danger", "role": "stinger", "at": P(1.6, -45.0),
                   "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Crane",
    "premise": "The long line of the migrating V: neck ahead, legs behind, broad slotted wings rowing slowly. The feeling "
               "is distance - it is going somewhere far and does not stop.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.5,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "cranes, storks, herons in flight", "kept": ["neck straight ahead", "legs trailing", "broad fingered wingtips"],
              "changed": ["the neck is a bare wire ahead of the heart, no head", "the two legs end in stings", "two identical faces, no up"],
              "vessel": "no hull is a crane"},
    "spindles": [neck, core] + limbs + legs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "A long steady migrant: it holds its line, turns wide, and rows on with slow deep beats."},
}
