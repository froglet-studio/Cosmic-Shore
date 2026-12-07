"""HUMMINGBIRD: a hovering nectar-drinker of the HyperSea, the single flyer of a darting, glittering flock.

THE REAL ANIMAL: a plump bead, a needle bill far longer than it should be, two wings beaten into a blur, a forked tail.
It moves by hovering in place and darting sideways, faster than the eye.
THE HYPERSEA'S: the needle bill is the signature and it lies ON the axis, straight ahead of the crystal (the crystal
is the bead's bright throat). The two wings are a mirrored pair (N=2) of short blur-fans, beaten fast and wide
(sway_hz high) and fringed with fine barbs so they read as motion, not a sheet. The forked tail is two webbed forks.

1. A child draws: a bead, a needle, two blurred fans, a fork.
2. It moves: a hover and a dart; the fans never stop.
3. Vessels: no hull is a hummingbird.
4. No up: N=2, both faces identical. The bill keeps the animal (it is on the axis); the wings already come in a pair;
   the forked tail becomes two forks, one on each face. It still reads as the bird.
SILHOUETTE FIX (2026-12-06): the outline read as the Ray (0.27). The blur-fans now sweep FORWARD (tips at z +4.6,
the hover pose) and the forked tail spreads wide (tips 14 out at z -28), so from afar it is a forward crescent over a
wide V, not a diamond on a line. Health plates moved onto the forks (a prism may not sit ahead of z -1.78).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
bill = K.grown("Bill", None, [[0, 0, 1.8], [0, 0, 3.6], [0, 0, 5.6], [0, 0, 7.5]], girth=(0.35, 0.05), design="spar", barbs=False)
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -10.0], [0, 0, -14.0]], girth=(1.6, 0.6), design="core")
quill = K.grown("Quill", "Core", [[0, 0, -14.0], [0, 0, -20.0], [0, 0, -27.0], [0, 0, -33.0]], girth=(0.3, 0.08), design="whip",
                sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
limbs, membranes, prisms = [], [], []
blur = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.35, "pow": 1.1}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Vane{k}", "Core", [P(1.4, -2.2), P(7.0, -0.6), P(13.0, 1.4), P(17.5, 3.6), P(20.0, 4.6)],
                   girth=(0.6, 0.12), design="spar", sway=blur,
                   barbs={"count": 12, "length": [1.0, 3.2], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 1.0})
    trail = K.grown(f"VaneTrail{k}", "Core", [P(1.3, -6.0), P(7.0, -5.2), P(13.0, -2.6), P(17.5, 1.0), P(20.0, 4.6)],
                    girth=(0.3, 0.08), design="vein", sway=dict(blur, phase=0.3))
    fork_a = K.grown(f"ForkA{k}", "Core", [P(1.0, -12.0), P(4.0, -16.0), P(9.0, -22.0), P(14.0, -28.0)],
                     girth=(0.35, 0.1), design="vein", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5})
    fork_b = K.grown(f"ForkB{k}", "Core", [P(0.8, -13.0), P(2.5, -17.5), P(5.0, -22.5), P(8.0, -27.0)],
                     girth=(0.3, 0.08), design="vein", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "phase": 0.3})
    limbs += [lead, trail, fork_a, fork_b]
    membranes.append({"name": f"Blur{k}", "a": lead["name"], "b": trail["name"], "across": 4})
    membranes.append({"name": f"Fork{k}", "a": fork_a["name"], "b": fork_b["name"], "across": 4})
    for tag, limb, t in (("a", fork_b, 0.6), ("b", fork_a, 0.45), ("c", fork_b, 0.92), ("d", fork_a, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Quill", "kind": "danger", "role": "stinger", "at": [0, 0, -35.5],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Hummingbird",
    "premise": "A hovering nectar-drinker grown round its crystal: a needle bill straight ahead, two short fans beaten "
               "into a blur, a forked tail. It is for delight: something tiny that stops dead in the air and looks at you.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 7.5,
    "sway_hz": 3.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trochilidae (hummingbirds)", "kept": ["the needle bill", "the blur of the wings", "the forked tail",
                                                            "the hover and dart"],
              "changed": ["two identical faces: the fork appears on both", "the crystal is the throat", "the tail ends in a sting"],
              "vessel": "no hull is a hummingbird"},
    "spindles": [bill, core] + limbs + [quill],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 4.0,
                   "suction": {"shape": "ram", "radius": 8.0},
                   "feel": "It hovers: stops dead, darts at once, turns on the spot. Its bill drinks what it touches."},
}
