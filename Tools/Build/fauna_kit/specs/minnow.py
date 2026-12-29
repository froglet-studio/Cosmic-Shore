"""The Minnow: a school of three silver fish, one ahead and one at each shoulder, turning as a single body.

THE REAL ANIMAL (Phoxinus phoxinus): a small smooth lens of a fish with a forked tail, one dark line down its flank, never alone.
THE HYPERSEA'S: N = 2, seen from above the school: the leader round the Etherion, a wingman off each side, tied to it by a thread of light. (Until 2026-12-24 it was three bare lenses.)

PRISMS: 3 on each side + 1 sting = 7, the count and sizes it always had.
MOTION: one shared flicker, tails all together.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 20.0
FLICK = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.8, "pow": 1.5}


def fish(name, parent, first, X, r, z, half, long, side):
    """One flank of a fish as a closed line: from its lip (r, z) round the outer side of its body and tail fork, back to its middle."""
    q = [(0.0, 0.0), (0.55, -0.10), (1.0, -0.30), (0.92, -0.50), (0.45, -0.72), (0.22, -0.80), (1.05, -1.02), (0.0, -0.90)]
    return K.grown(name, parent, ([first] if first else []) + [X(r + side * half * u, z + long * v) for u, v in q], girth=(1.3, 0.8), design="rib", section=2, step=1.5, sway=FLICK)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -14.0], [0, 0, -LONG]], girth=(1.2, 0.5), design="core", step=2.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.35, 0.1), design="spar", step=2.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    flank = fish(f"Flank{k}", None, P(0.3, -1.6), P, 0.2, 7.4, 4.6, 31.0, 1)
    fin = K.grown(f"Fin{k}", f"Flank{k}", [K.along(flank, 0.44)[0], P(7.4, -6.6), P(6.4, -8.4), P(4.2, -6.6)], girth=(0.8, 0.6), design="rib", section=2, step=1.4)
    lamp = K.grown(f"Lamp{k}", f"Flank{k}", [K.along(flank, 0.0)[0]] + [P(1.9 - 0.8 * math.cos(i * math.pi / 4), 3.4 + 0.8 * math.sin(i * math.pi / 4)) for i in range(9)], girth=(0.8, 0.8), design="rib", section=2, step=0.7)
    limbs += [flank, fin, lamp]
    tie = K.grown(f"Tie{k}", "Core", [P(0.6, -6.0), U(5.0, -5.2), U(10.0, -3.2), U(15.4, -1.4)], girth=(0.4, 0.3), design="spar", step=2.2)
    near = fish(f"Near{k}", f"Tie{k}", None, U, 15.4, -1.4, 3.7, 25.0, -1)
    far = fish(f"Far{k}", f"Near{k}", None, U, 15.4, -1.4, 3.7, 25.0, 1)
    look = K.grown(f"Look{k}", f"Far{k}", [K.along(far, 0.06)[0]] + [U(16.9 - 0.7 * math.cos(i * math.pi / 4), -4.6 + 0.7 * math.sin(i * math.pi / 4)) for i in range(9)], girth=(0.7, 0.7), design="rib", section=2, step=0.7)
    limbs += [tie, near, far, look]
    membranes.append(K.web(near, far, 4))
    prisms += K.plates(flank, (0.52,), (0.5, 1.2, 3.0)) + K.plates(near, (0.36,), (0.5, 1.2, 3.0)) + K.plates(far, (0.36,), (0.5, 1.2, 3.0))
membranes.append(K.web("Flank0", "Flank1", 5))
prisms.append(K.sting(tail, -LONG - 11.6, 5.0))
SKIN = ["Lamp{k}", "Look{k}", "Fin{k}", "Near{k}", "Tie{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the dart: silver, and then not there.", grow=[("stream", "Far{k}", 0.86, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the sword school: bright and dangerous.", grow=[("blade", "Far{k}", 0.34, (1.0, 0.0, -0.4), 9.0)], thorns=["Far{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the bait ball: closed up, shoulder to shoulder.", grow=[("prop", "Flank{k}", 0.56, (0.9, 0.0, -0.6), 6.0)]),
    "Space": K.form(limbs, N, "the scatter: a school spread thin across open water.", grow=[("thread", "Far{k}", 0.86, (0.4, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Minnow",
    "premise": "Three little silver fish in close order round one Etherion, a school that is one body. It is for the safety of numbers: the flash of many turning at once.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.1,
    "lead": 7.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "minnows, shiners, sardines in a bait ball", "kept": ["a smooth lens of a body", "the forked tail", "the school"],
              "changed": ["three fish share one heart", "a thread of light holds the order"],
              "vessel": "no hull is a school"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 3.5,
                   "feel": "A school under you: quick to dart and quicker to stop. Turn sharp; stay together."},
}
