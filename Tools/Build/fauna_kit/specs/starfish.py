"""Starfish: the five-armed walker of the pools, broad tapering arms edged in blocks, a net over each, and a ring in the middle.

THE REAL ANIMAL (Oreaster, the cushion star): five thick arms that melt into one another with no neck between them, a border of blunt plates all the way round, a
raised net of knobs over the top, and rows of soft tube feet that ripple along the grooves beneath.
THE HYPERSEA'S: N = 5, face on. It travels face first and tips each arm back like a parasol half blown inside out. The Brittlestar has thin snakes for arms; this has none.

PRISMS: 3 up each arm (15) + a sting at each tip (5) = 20.
MOTION (science): the arms curl at the tips one after another, a slow wave round the ring.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
LEAN = 0.34                                                                                      # how far an arm tips back for every unit it reaches
limbs, membranes, prisms = [], [], []
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(1.6, 1.0), design="core", step=2.4)
TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    curl = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.3, "pow": 2.0, "phase": TAU * k / N}
    def B(along, across, a=a, up=0.0):
        """A point on this arm: `along` it from the heart, `across` it, `up` off its face."""
        return K.polar(math.hypot(along, across), a + math.atan2(across, along), -3.4 - LEAN * along - 0.004 * along * along - up)
    mid = K.grown(f"Arm{k}", "Core", [B(0.6, 0.0), B(14.0, 0.0), B(28.0, 0.0), B(43.0, 0.0)], girth=(1.6, 0.4), design="rib", section=2, step=3.2, sway=curl)
    limbs.append(mid)
    for s in (-1, 1):
        n = "L" if s < 0 else "R"
        rim = [B(11.6, s * 11.6 * math.tan(math.pi / N))]                                          # starts in the fork between two arms
        for along, w in ((14.0, 9.2), (21.0, 7.9), (28.0, 6.2), (35.0, 4.2), (40.6, 2.2)):
            rim += [B(along, s * w), B(along + 2.6, s * (w - 1.2))]
        edge = K.grown(f"Rim{k}{n}", "Core", [B(0.8, 0.0)] + rim + [B(43.0, 0.0)], girth=(0.7, 0.5), design="rib", section=2, step=2.6, sway=curl)
        limbs.append(edge)
        membranes.append(K.web(mid, edge, 4))
    prisms += K.plates(mid, (0.30, 0.54, 0.78), (0.7, 2.2, 4.4))
    tip = K.along(mid, 1.0)[0]                                                                   # the stings all point straight behind
    prisms.append({"name": f"Sting{k}", "spindle": f"Arm{k}", "kind": "danger", "role": "stinger", "at": [round(tip[0], 4), round(tip[1], 4), round(tip[2] - 1.6, 3)], "size": [0.5, 0.5, 4.6], "axis": [0.0, 0.0, -1.0]})
FORMS = {
    "Time": K.form(limbs, N, "one tide, walked in a minute.", grow=[("stream", "Rim{k}L", 0.7, (0.4, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "every plate on edge.", grow=[("blade", "Rim{k}R", 0.4, (1.0, 0.0, -0.4), 6.0)], thorns=["Arm{k}"], bare=["Rim{k}L", "Rim{k}R"]),
    "Mass": K.form(limbs, N, "holding on, and it will win.", grow=[("prop", "Rim{k}L", 0.4, (1.0, 0.0, -0.6), 6.0)]),
    "Space": K.form(limbs, N, "a star let out of its pool.", grow=[("thread", "Rim{k}R", 0.94, (1.0, 0.0, 0.2), 22.0)]),
}
SPEC = {
    "species": "Starfish",
    "premise": "A five-armed star with a thick jagged border and a net over every arm, tipping forward one curl at a time. It is for patience: it holds on longer than anything else can.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.25,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Asteroidea (sea stars), the cushion star Oreaster", "kept": ["five broad arms with no neck between", "the border of blunt plates", "the net over the top", "the slow curl of the tips"],
              "changed": ["it flies face first, so there is no up", "each arm ends in a sting"], "vessel": "no hull is a star"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0,
                   "feel": "It opens, curls and pulls. Slow, but nothing shakes it off."},
}
