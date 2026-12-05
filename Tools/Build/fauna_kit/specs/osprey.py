"""Grapnel Osprey: a plunging hunter of the HyperSea that drops on a flock and snatches with great hooked talons.

THE REAL ANIMAL (Pandion haliaetus): 1. a child draws a long crooked wing (an M, bent at the wrist), a hooked beak
and big hooked talons thrust forward. 2. It moves by the PLUNGE: a hover, then a dive with talons flung ahead.
3. No vessel is an osprey; the Shrike creature is a closed teardrop of folded blades, this is wide open and crooked.
4. With no up, the crooked span repeats three times (shoulder swept back, hand flung out at the wrist), and the
talons, which a real osprey swings down from below, sit between the spans: three grapnel arms, each ending in two
curled hooks that reach out and curl forward, so end-on it is a six-point star of span and hooks.
THE HYPERSEA'S: body plan "crooked span and grapnels": a long core, each span a shoulder spar bent at the wrist into a
swept hand with a hind vein and membrane, three grapnel arms each ending in two curled hooks, and a lance behind.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.5, 0.5), design="core")
lance = K.grown("Lance", "Core", [[0, 0, -24.0], [0, 0, -34.0], [0, 0, -44.0]], girth=(0.35, 0.08), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.8, "waves": 1.2})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 0, 1], "amp": 2.5, "waves": 0.5, "pow": 1.5, "phase": 0.0}
    arm = K.grown(f"Arm{k}", "Core", [P(1.4, -3.0), P(6.0, -8.0), P(11.0, -14.0), P(16.0, -20.0)],
                  girth=(1.0, 0.45), design="spar", sway=dict(beat, amp=1.2))
    hand = K.grown(f"Hand{k}", f"Arm{k}", [P(16.0, -20.0), P(24.0, -17.0), P(32.0, -12.5), P(40.0, -9.0), P(46.0, -9.5)],
                   girth=(0.5, 0.12), design="spar", sway=beat)
    vein = K.grown(f"Vein{k}", "Core", [P(1.3, -16.0), P(12.0, -23.0), P(24.0, -22.0), P(34.0, -17.0), P(42.0, -14.0)],
                   girth=(0.4, 0.12), design="vein", sway=dict(beat, amp=2.0))
    limbs += [arm, hand, vein]
    membranes.append({"name": f"Span{k}", "a": f"Hand{k}", "b": f"Vein{k}", "across": 5})
    for tag, limb, t in (("a", hand, 0.6), ("b", hand, 0.9), ("c", vein, 0.75)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 3.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=180.0 / N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    grip = {"dir": "radial", "amp": 1.0, "waves": 0.4, "pow": 1.4, "phase": 0.5}
    grap = K.grown(f"Grapnel{k}", "Core", [P(1.4, -6.0), P(10.0, -11.0), P(20.0, -13.0), P(30.0, -10.0)],
                   girth=(0.8, 0.35), design="spar", sway=grip)
    limbs.append(grap)
    for h, (dr, dz) in enumerate(((-2.5, 0.8), (2.5, 0.8))):
        hook = K.grown(f"Hook{k}{h}", f"Grapnel{k}",
                       [P(30.0, -10.0), P(34.0 + dr, -6.5 + dz), P(39.0 + dr, -4.5 + dz), P(42.0 + dr, -7.5), P(40.0 + dr, -11.5)],
                       girth=(0.4, 0.08), design="spar", section=2, sway=dict(grip, amp=0.8, phase=0.3 * h))
        limbs.append(hook)
    at, axis = K.along(grap, 0.7)
    prisms.append({"name": f"Knuckle{k}", "spindle": grap["name"], "kind": "health", "at": at,
                   "size": [0.6, 1.4, 2.8], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -48.0],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Osprey",
    "premise": "A Grapnel Osprey: a long crooked span grown round its Etherion and three great grappling arms set "
               "between its spans. It hangs, it plunges, it snatches from below and climbs away.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pandion haliaetus (the osprey) and its feet-first plunge",
              "kept": ["the long crooked wing bent at the wrist", "great hooked talons thrust out", "the plunge"],
              "changed": ["three crooked spans and three grapnels between: no up",
                          "each talon is two curled hooks on a grapnel arm", "a lance sting behind"],
              "vessel": "no hull is an osprey; the Shrike creature is a closed teardrop of folded blades"},
    "spindles": [core] + limbs + [lance],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 38.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8,
                   "aim_cone": 40.0,
                   "feel": "Long, heavy and crooked: hang above a flock, then plunge and rake it with the grapnels."},
}
