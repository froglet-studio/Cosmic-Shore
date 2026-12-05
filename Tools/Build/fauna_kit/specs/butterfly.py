"""Butterfly: a painted migrant of the HyperSea, the single flyer of a monarch-like migrating cloud.

THE REAL ANIMAL: two huge painted wings a side that read as ONE broad sail (fore and hind wing overlapping into a
single lobed fan), a thin body, two club-tipped antennae; it flaps slowly, deep strokes, and glides in long drifts.
THE HYPERSEA'S: no up, so it is two-fold: each face carries one great fan wing ribbed by THREE spars from one root
(lead, mid, hind) with two painted panels woven between them, so fore and hind wing are one continuous sail far wider
than the body is long. Two thin club-tipped feelers lead the crystal. Short body, short sting stub. No hull is one.
Step 1: child draws two big heart-shaped wings, a stick, two lollipop antennae. Moves: slow deep flap, then glide.
No up: a butterfly seen from above is already a mirrored pair; N=2 keeps it a butterfly.
Plan: a RIBBED FAN WING (three spars from one root, two contiguous panels, span > length) with clubbed feelers;
distinct from the Moth (separate fore and hind wings each between its own two edges), the Dragonfly (four long thin
vanes on a long tail) and the Mayfly (rod and filaments).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -12.0], [0, 0, -17.0], [0, 0, -22.0], [0, 0, -26.0]], girth=(0.5, 0.16), design="spar",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.4, "pow": 1.2}
    lead = K.grown(f"LeadRib{k}", "Core", [P(1.0, -3.0), P(10.0, -0.8), P(22.0, -1.0), P(32.0, -4.0), P(36.0, -9.0)],
                   girth=(0.7, 0.16), design="spar", sway=beat)
    mid = K.grown(f"MidRib{k}", "Core", [P(1.0, -5.0), P(11.0, -9.0), P(22.0, -13.0), P(31.0, -15.0), P(36.0, -9.0)],
                  girth=(0.5, 0.14), design="vein", sway=dict(beat, phase=0.15))
    hind = K.grown(f"HindRib{k}", "Core", [P(1.0, -8.0), P(6.0, -16.0), P(13.0, -22.0), P(22.0, -21.0), P(31.0, -15.0)],
                   girth=(0.5, 0.14), design="vein", sway=dict(beat, phase=0.3))
    feeler = K.grown(f"Feeler{k}", "Core", [P(1.2, -1.6), P(2.5, 1.0), P(4.2, 3.2), P(6.0, 5.0)], girth=(0.25, 0.08), design="spar",
                     sway={"dir": "radial", "amp": 0.6, "waves": 0.5},
                     barbs={"count": 6, "length": [0.3, 1.4], "angle": 70.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.2})
    limbs += [lead, mid, hind, feeler]
    membranes.append({"name": f"ForeSail{k}", "a": f"LeadRib{k}", "b": f"MidRib{k}", "across": 7})
    membranes.append({"name": f"HindSail{k}", "a": f"MidRib{k}", "b": f"HindRib{k}", "across": 6})
    for tag, limb, t in (("a", lead, 0.8), ("b", mid, 0.7), ("c", hind, 0.62)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Scale{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -28.5],
               "size": [0.5, 0.5, 4.5], "axis": [0, 0, 1]})

SPEC = {
    "species": "Butterfly",
    "premise": "A painted migrant grown round its crystal: one great ribbed fan of a wing on each face, far wider than it "
               "is long, and two club-tipped feelers held ahead. It is for the slow river of a migrating cloud.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lepidoptera: Papilionoidea (monarchs, swallowtails)",
              "kept": ["one broad painted sail of fore and hind wing", "club-tipped antennae", "slow deep flap and glide"],
              "changed": ["two identical faces: no up", "a sting on the body's stub"],
              "vessel": "no hull is a butterfly"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 24.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.0,
                   "feel": "Slow deep wingbeats, then a long drift: it migrates more than it chases."},
}
