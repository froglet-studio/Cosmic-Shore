"""Shrike Comet: a lone stooping hunter of the HyperSea that drops through a murmuration like a thrown blade.

THE REAL ANIMAL (a falcon in its stoop, and the shrike's hooked beak): 1. a child draws a hooked beak, a narrow
teardrop of wings folded tight to the body, and (for the comet) a long bright streak behind. 2. It moves in ONE
motion: the stoop, a straight committed dive with the wings swept back and closed, then a hard pull-out.
3. No vessel is a shrike; the Marlin creature is a three-keeled spear with no hook and no streak, the Ray is open wings.
4. With no up, the beak goes ON the axis as a closed hook: three short lobes curl forward and inward round the
Etherion into one cone. The folded wings repeat three times as narrow swept blades hugging the body (a teardrop from
every side), and each blade tip runs on into a comet streamer. The streak and the sting stay on the axis.
THE HYPERSEA'S: body plan "folded stoop with a hooked prow": a heavy core, four woven blades (a spar and an inner vein
with a narrow membrane between) folded back along it, a hooked prow ahead, a comet tail of streamers and one lance.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0]], girth=(1.5, 0.5), design="core")
lance = K.grown("Lance", "Core", [[0, 0, -32.0], [0, 0, -46.0], [0, 0, -60.0]], girth=(0.35, 0.07), design="whip",
                sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 1.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=30.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    hook = K.grown(f"Hook{k}", "Core", [P(1.4, -1.8), P(3.2, 1.2), P(2.8, 4.2), P(1.2, 6.0)], girth=(0.7, 0.15),
                   design="spar", sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
    blade = K.grown(f"Blade{k}", "Core", [P(1.3, -3.0), P(10.0, -6.0), P(19.0, -12.0), P(25.0, -21.0), P(27.0, -31.0)],
                    girth=(0.8, 0.2), design="spar", sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "pow": 1.5})
    inner = K.grown(f"Fold{k}", "Core", [P(1.2, -9.0), P(7.0, -15.0), P(15.0, -23.0), P(22.0, -31.0)],
                    girth=(0.4, 0.15), design="vein", sway={"dir": "radial", "amp": 1.0, "waves": 0.5, "pow": 1.5})
    streak = K.grown(f"Streak{k}", f"Blade{k}", [P(27.0, -31.0), P(33.0, -37.0), P(38.0, -44.0), P(42.0, -52.0)],
                     girth=(0.25, 0.04), design="tendril", sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 1.8, "phase": 0.6 + 0.4 * k})
    limbs += [hook, blade, inner, streak]
    membranes.append({"name": f"Web{k}", "a": f"Blade{k}", "b": f"Fold{k}", "across": 5})
    for tag, limb, t in (("a", streak, 0.55), ("b", blade, 0.55), ("c", blade, 0.85)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -64.0],
               "size": [0.6, 0.6, 8.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Shrike",
    "premise": "A Shrike Comet: a lone hunter grown round its Etherion, a hooked prow, three blades folded tight for the "
               "stoop and a comet's streak behind. It is for the thrill of the dive: one line, one strike, gone.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.5,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "the peregrine's stoop and the shrike's hooked beak",
              "kept": ["the hooked beak", "wings folded back for the dive", "a single committed stoop"],
              "changed": ["three folded blades round the axis: no up", "the hook is a closed cone round the Etherion",
                          "a comet streak of streamers and a lance behind"],
              "vessel": "no hull is a shrike; the Marlin creature is a keeled spear with no hook or streak"},
    "spindles": [core] + limbs + [lance],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 44.0, "mouth_reach": 38.0, "attack": "charge", "turn_rate": 4.0, "speed_ease": 2.0,
                   "aim_cone": 30.0, "charge": {"speed_scale": 2.6, "seconds": 0.7},
                   "feel": "Fast, heavy, committed. Climb, line up on a flock, RT to stoop through it; then come round."},
}
