"""Mayfly: a dancing swarm-flyer of the HyperSea: a slim ringed rod, two tall sails, two small ones, and three hairs longer than all the rest of it.

THE REAL ANIMAL: big triangular glassy forewings held well forward, hindwings a tenth of their size, a slim ringed body curving up, long forelegs held out in front like feelers, and three very long tail hairs.
THE HYPERSEA'S: N = 2, seen from above, the sails spread. (Until 2026-12-24 it was three leaves on a stick.)

PRISMS: 1 on each sail + 2 down each outer hair + 3 stings, one to a hair = 9, the count and sizes it always had.
MOTION: a pulse up and a slow drift down; the hairs trail the dance.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
BEAT = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.25, "pow": 1.3}
HAIR = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.8, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.3, 0.6), design="core", step=2.4)
tail = K.grown("Hair", "Core", [[0, 0, -LONG], [0, 0, -46.0], [0, 0, -62.0], [0, 0, -78.0]], girth=(0.7, 0.12), design="spar", section=2, step=4.0, sway=HAIR)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.18, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.6, -2.8), P(3.0, -2.6), P(3.8, 0.0), P(3.0, 2.6), P(0.3, 3.4)], girth=(1.0, 0.8), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -2.6), P(3.6, -5.0), P(3.8, -10.0), P(2.2, -14.0), P(1.9, -22.0), P(1.0, -LONG + 0.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    reach = K.grown(f"Reach{k}", f"Side{k}", [K.along(side, 0.10)[0], P(6.6, 2.0), P(5.6, 9.0), P(7.6, 17.0)], girth=(0.9, 0.15), design="spar", section=2, step=2.4, sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.3})
    limbs += [face, side, reach]
    for j in range(5):                                                                                # the rings of the slim body
        z = -14.6 - 3.2 * j
        w = 2.15 - 0.2 * j
        limbs.append(K.grown(f"Ring{k}_{j}", "Core", [[0, 0, z], P(0.5 * w, z - 0.3), P(w, z)], girth=(0.9, 0.9), design="rib", section=2, step=1.4))
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -4.4), U(8.0, -3.4), U(17.0, -2.6), U(26.0, -3.6), U(33.0, -7.4)], girth=(1.1, 0.4), design="rib", section=2, step=2.6, sway=BEAT)
    ribs = [lead]
    for j, (r, z) in enumerate(((35.4, -12.4), (32.6, -18.0), (25.0, -21.6), (15.0, -20.6), (6.6, -14.6))):  # a tall sail, fan-veined and round at the corner
        ribs.append(K.grown(f"Vein{k}_{j}", "Core", [P(0.6, -4.9 - 0.5 * j), U(0.5 * r, -5.0 + 0.5 * (z + 5.0) + 1.6 - 0.5 * j), U(r, z)], girth=(0.6, 0.35), design="rib", section=2, step=2.8, sway=BEAT))
    limbs += ribs
    membranes += [K.web(p, q, 2) for p, q in zip(ribs, ribs[1:])]
    small = K.grown(f"Flap{k}", "Core", [P(0.6, -9.6), U(6.0, -15.0), U(11.0, -20.6), U(11.4, -25.0), U(7.0, -24.6), U(2.4, -17.6), P(0.6, -11.6)], girth=(0.8, 0.5), design="rib", section=2, step=2.0, sway=BEAT)
    limbs.append(small)
    line = K.grown(f"Line{k}", "Core", [P(0.5, -LONG + 0.6), P(6.0, -44.0), P(13.0, -60.0), P(22.0, -78.0)], girth=(0.7, 0.12), design="spar", section=2, step=4.0, sway=HAIR)
    limbs.append(line)
    prisms += K.plates(lead, (0.62,), (0.5, 1.0, 3.0)) + K.plates(line, (0.34, 0.66), (0.5, 1.0, 3.0))
    prisms.append({"name": f"Sting{k}", "spindle": f"Line{k}", "kind": "danger", "role": "stinger", "at": P(22.2, -80.3), "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})
membranes += [K.web("Face0", "Face1", 2), K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -77.8, 5.0))
SKIN = ["Side{k}", "Flap{k}"] + [f"Vein{{k}}_{j}" for j in range(5)]

K.stout_all(["Reach#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the dun: one evening, and all of it dancing.", grow=[("stream", "Pinion{k}", 0.96, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the lance: the sails go up like blades.", grow=[("blade", "Pinion{k}", 0.55, (0.3, 0.0, 1.0), 9.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the nymph: a year under the stones first.", grow=[("prop", "Pinion{k}", 0.80, (0.4, 0.0, 1.0), 8.0)]),
    "Space": K.form(limbs, N, "the spinner: spent, and drifting down.", grow=[("thread", "Vein{k}_1", 0.96, (0.5, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Mayfly",
    "premise": "A slender dancer grown round its crystal: two tall glassy sails, two small ones, and three hairs trailing far "
               "behind, each with a sting at its tip. It is for the brief joy of a dusk swarm rising and falling.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.7,
    "lead": 17.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ephemeroptera (mayflies)",
              "kept": ["a slender body", "small upright glassy wings", "very long trailing tail filaments", "the rise-and-fall dance"],
              "changed": ["both faces are the same: no up", "each hair ends in a sting"],
              "vessel": "no hull is a mayfly"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 1.6, "glide": 0.7, "glide_turn": 8.0},
                   "feel": "A dancer: it bobs up in bursts and drifts, filaments trailing long behind."},
}
