"""Albatross: the long-winged soarer of the murmurations, a stout cigar and two wings so long and narrow that it almost never beats them.

THE REAL ANIMAL (Diomedea): a heavy hooked bill, a barrel of a body, a short wedge of a tail, and the longest wings of any bird: narrow as a ruler, bent
forward at one joint and back at the next, ending in a point of a few long feathers.
THE HYPERSEA'S: N = 2, seen from above; both faces are the same.

PRISMS: 3 along each wing (6) + 1 sting = 7.
MOTION (science): it shears: a slow tilt that walks out along the wing, tip last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
SHEAR = {"dir": [0, 1, 0], "amp": 4.6, "waves": 0.45, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.6, 0.8), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.6, 0.12), design="spar", step=2.8)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.08, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.4), P(3.0, -3.0), P(3.3, 0.0), P(2.0, 3.0), P(1.4, 5.6), P(1.5, 8.0), P(0.3, 10.0)], girth=(0.8, 0.3), design="rib", section=2, step=1.9)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -3.0), P(3.4, -6.4), P(5.0, -12.0), P(4.6, -20.0), P(2.6, -27.0), P(0.6, -LONG + 0.6)], girth=(0.9, 0.5), design="rib", section=2, step=2.8)
    limbs += [face, side]
    lead = K.grown(f"Bow{k}", "Core", [P(0.6, -8.0), U(12.0, -7.6), U(28.0, -4.6), U(44.0, -7.0), U(62.0, -13.4), U(82.0, -25.0)], girth=(1.5, 0.3), design="rib", section=2, step=4.0, sway=SHEAR)
    hem = [P(0.6, -19.0)]
    for j in range(11):                                                                          # the feathers' ends: a hem with shallow notches
        r = 9.0 + 6.4 * j
        z = -17.6 + 3.0 * math.sin(min(1.0, j / 4) * math.pi / 2) - 0.21 * max(0, j - 3) ** 2
        hem += [U(r, z), U(r + 4.0, z + 0.9)]
    hem.append(U(81.0, -26.4))
    edge = K.grown(f"Edge{k}", "Core", hem, girth=(0.6, 0.3), design="rib", section=2, step=3.0, sway=SHEAR)
    limbs += [lead, edge]
    membranes.append(K.web(lead, edge, 4))
    prisms += K.plates(lead, (0.16, 0.50, 0.76), (0.5, 1.8, 4.6))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 3.0), P(3.6, -LONG - 1.0), P(6.4, -LONG - 9.0)], girth=(0.7, 0.3), design="rib", section=2, step=2.4)
    inner = K.grown(f"Inner{k}", "Core", [P(0.4, -LONG + 0.6), P(1.4, -LONG - 4.0), P(2.2, -LONG - 11.0)], girth=(0.5, 0.2), design="rib", section=2, step=2.8)
    limbs += [fan, inner]
    membranes.append(K.web(fan, inner, 3))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 4), K.web("Inner0", "Inner1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "a week on one wind.", grow=[("stream", "Bow{k}", 0.97, (0.4, 0.0, -1.0), 34.0)]),
    "Charge": K.form(limbs, N, "the squall under it.", grow=[("blade", "Fan{k}", 0.95, (0.7, 0.0, -1.0), 9.0)], thorns=["Bow{k}"], bare=["Edge{k}", "Side{k}", "Inner{k}"]),
    "Mass": K.form(limbs, N, "come down to nest.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.4), 9.0)]),
    "Space": K.form(limbs, N, "twice round the cold sea.", grow=[("thread", "Bow{k}", 0.97, (1.0, 0.0, -0.4), 40.0)]),
}
SPEC = {
    "species": "Albatross",
    "premise": "A wire cross wider than any body in the sea, soaring on the thermal columns without a beat. The feeling is "
               "patience: it owns the long straight line and cannot turn.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.25,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "albatrosses, petrels, shearwaters", "kept": ["very long narrow jointed wings", "the slow tip-to-tip shear"],
              "changed": ["one narrow sheet notched into feathers at the tip and along the hem",
                          "two identical faces, no up"],
              "vessel": "no hull is an albatross"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "feel": "Huge and patient: it glides fast and straight, turns wide, and is slow to lose its speed."},
}
