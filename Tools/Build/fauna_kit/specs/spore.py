"""The Spore Drifter: a sluggish puffball cloud, a cluster of soft fuzzy balls drifting round its crystal.

THE REAL ANIMAL (a puffball fungus / a drifting dandelion head, given life): a child draws a bunch of round fluffy
clouds stuck together, and a few wisps of spore trailing off. It barely moves: it drifts, and the puffs swell and sag.
THE HYPERSEA'S: the signature is the CLUSTER OF PUFFS. Each puff is a short curled stalk so thick with soft radial
fibres that it reads as a ball, not a line. Five big puffs ring the crystal wide and flat and five smaller ones sit in the gaps,
further back, so from any side it is a lumpy cloud. Wisps of spore drift behind from the small puffs, and one straight
wisp on the axis carries the sting. No up: a cloud has none, and the repeat round the axis is the cloud.
1. Child draws: round clouds in a bunch, wisps.  2. Moves: drifts; the puffs swell and sag.
3. Vessel: no hull is a cloud.  4. No up: nothing to lose; the puffs repeat round the axis.

For a rider: very slow, soft and forgiving; it grazes what drifts into it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0]], girth=(1.4, 0.8), design="core")
wisp = K.grown("Wisp", "Core", [[0, 0, -9.0], [0, 0, -20.0], [0, 0, -30.0], [0, 0, -38.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.8})
fuzz_big = {"count": 22, "length": [4.5, 3.5], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.6}
fuzz_small = {"count": 16, "length": [3.2, 2.4], "angle": 90.0, "sides": 2, "dir": "tangent", "flutter": 0.6}
swell = {"dir": "radial", "amp": 1.8, "waves": 0.3, "pow": 1.1}
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    puff = K.grown(f"Puff{k}", "Core", [P(1.0, -3.0), P(11.7, -2.4), P(22.1, -2.7), P(26.0, -5.4), P(22.1, -7.8)],
                   girth=(0.9, 0.3), design="tendril", barbs=fuzz_big, sway=dict(swell, phase=0.7 * k))
    limbs.append(puff)
    at, axis = K.along(puff, 0.75)
    prisms.append({"name": f"Cap{k}", "spindle": f"Puff{k}", "kind": "health", "at": at, "size": [0.6, 1.8, 2.6], "axis": axis})
for k, a in enumerate(K.angles(N, phase=90.0 + 36.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    bud = K.grown(f"Bud{k}", "Core", [P(1.0, -7.0), P(5.0, -11.0), P(9.0, -17.0), P(10.0, -22.0), P(8.0, -25.0)],
                  girth=(0.7, 0.25), design="tendril", barbs=fuzz_small, sway=dict(swell, phase=0.7 * k + 1.2))
    trail = K.grown(f"Drift{k}", f"Bud{k}", [P(8.0, -25.0), P(10.0, -29.0), P(8.5, -33.0), P(10.5, -36.0)],
                    girth=(0.18, 0.05), design="vein", sway={"dir": "tangent", "amp": 2.5, "waves": 1.2, "phase": 0.9 * k})
    limbs += [bud, trail]
    at, axis = K.along(bud, 0.7)
    prisms.append({"name": f"BudCap{k}", "spindle": f"Bud{k}", "kind": "health", "at": at, "size": [0.6, 1.4, 2.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wisp", "kind": "danger", "role": "stinger", "at": [0, 0, -41.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Spore",
    "premise": "A sluggish drifting cloud of soft puffballs grown round its crystal: five big fuzzy puffs, five small "
               "ones in the gaps, wisps of spore trailing. It is for calm: the slow, harmless thing you drift beside.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.25,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lycoperdon (puffballs), dandelion seed heads", "kept": ["round fuzzy puffs in a cluster", "spore wisps drifting off"],
              "changed": ["the puffs ring one axis: no up", "a wisp on the axis carries the sting"],
              "vessel": "no hull is a cloud"},
    "spindles": [core] + limbs + [wisp],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 18.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "Very slow and soft: it drifts more than it swims, and grazes what floats in front of it; its puffs flick at a vessel that crowds it."},
}
