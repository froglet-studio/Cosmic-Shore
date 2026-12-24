"""Pterosaur: the long-winged soarer of the murmuration, a spearing beak and a crest on the axis, one finger per wing.

THE REAL ANIMAL (Pteranodon): a toothless spear of a beak balanced by a long crest behind, a small body, and two very long wings of skin, each held by one
enormous finger, with three small claws at the bend; short hind limbs trail together.
THE HYPERSEA'S: N = 2, seen from above. The heart rides in the root of the beak.

PRISMS: 2 on each wing (4) + 1 sting = 5.
MOTION (science): it soars: a slow shallow beat that starts at the shoulder and reaches the finger late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SET = 2, 52.0, 12.0                                                                   # SET: how far the body hangs behind the heart, which rides in the beak
BEAT = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.35, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(1.6, 0.8), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 15.0]], girth=(0.8, 0.12), design="spar", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - SET)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - SET)
    U = lambda r, z, h=0.07, a=a: K.lifted(r, a, z - SET, h * r)
    beak = K.grown(f"Beak{k}", "Core", [P(0.6, -2.4), P(4.2, -3.4), P(4.4, 1.0), P(3.3, 8.0), P(2.7, 13.0), P(1.2, 20.0), P(0.3, 28.0)], girth=(0.9, 0.3), design="rib", section=2, step=2.6)
    crest = K.grown(f"Crest{k}", "Core", [Q(0.6, 2.0), Q(5.4, 0.6), Q(11.0, -6.0), Q(15.0, -17.0)], girth=(1.0, 0.3), design="rib", section=2, step=2.8)
    under = K.grown(f"Under{k}", "Core", [Q(0.6, -5.0), Q(4.0, -8.0), Q(8.6, -11.6), Q(15.0, -17.0)], girth=(0.6, 0.3), design="rib", section=2, step=3.2)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -5.0), P(2.8, -8.0), P(3.0, -13.0), P(5.8, -18.0), P(5.6, -26.0), P(3.0, -35.0), P(0.6, SET - LONG + 0.4)], girth=(0.9, 0.5), design="rib", section=2, step=3.0)
    limbs += [beak, crest, under, side]
    membranes.append(K.web(crest, under, 3))
    tip = U(71.0, -45.0)
    lead = K.grown(f"Finger{k}", "Core", [P(0.6, -16.0), U(10.0, -19.0), U(19.0, -13.0), U(28.0, -7.4), U(30.0, -7.4), U(42.0, -14.0), U(57.0, -28.0), tip], girth=(1.7, 0.3), design="rib", section=2, step=3.2, sway=BEAT)
    middle = K.grown(f"Vein{k}", "Core", [P(0.6, -20.0), U(12.0, -23.0), U(26.0, -19.0), U(42.0, -25.6), U(57.0, -36.6), U(69.0, -45.6)], girth=(0.4, 0.2), design="rib", section=2, step=4.2, sway=BEAT)
    trail = K.grown(f"Edge{k}", "Core", [P(0.6, -36.0), U(8.0, -37.6), U(18.0, -33.0), U(32.0, -33.0), U(48.0, -39.6), U(62.0, -46.0), tip], girth=(0.7, 0.2), design="rib", section=2, step=3.8, sway=BEAT)
    limbs += [lead, middle, trail]
    membranes += [K.web(lead, middle, 3), K.web(middle, trail, 3)]
    prisms += K.plates(lead, (0.30, 0.68), (0.5, 2.2, 5.0))
    at = U(29.0, -7.4)
    near = min((K.along(lead, i / 80)[0] for i in range(81)), key=lambda p: math.dist(p, at))
    for j in range(3):                                                                           # the claws at the bend
        r, z = math.hypot(near[0], near[1]), near[2] + SET
        limbs.append(K.grown(f"Claw{k}_{j}", f"Finger{k}", [near, U(r + 1.6 + 2.4 * j, z + 6.0 - 1.2 * j)], girth=(1.2, 0.1), design="spar", section=2, step=2.4, sway=BEAT))
    hind = K.grown(f"Hind{k}", "Core", [P(0.6, SET - LONG + 3.0), P(4.6, SET - LONG - 4.0), P(5.4, SET - LONG - 12.0), P(8.0, SET - LONG - 17.0)], girth=(1.3, 0.3), design="spar", section=2, step=2.8)
    limbs.append(hind)
membranes += [K.web("Beak0", "Beak1", 3), K.web("Side0", "Side1", 3)]
prisms.append(K.sting(tail, -LONG - 14.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "an hour without one beat.", grow=[("stream", "Finger{k}", 0.97, (0.5, 0.0, -1.0), 34.0)]),
    "Charge": K.form(limbs, N, "the stoop, claws first.", grow=[("blade", "Hind{k}", 0.95, (0.6, 0.0, -1.0), 10.0)], thorns=["Finger{k}"], bare=["Vein{k}", "Edge{k}", "Side{k}", "Crest{k}", "Under{k}"]),
    "Mass": K.form(limbs, N, "a shadow that takes a while to pass.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "no shore in sight.", grow=[("thread", "Finger{k}", 0.97, (1.0, 0.0, -0.4), 40.0)]),
}
SPEC = {
    "species": "Pterosaur",
    "premise": "The long-winged soarer of the murmuration: a spear beak ahead, a crest standing off the crystal, and two "
               "long narrow sails each held out on one great finger. It soars over the flock and rarely beats.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.45,
    "lead": 16.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "pterosaurs (Pteranodon)", "kept": ["spear beak", "backswept crest", "one-finger wing membrane", "soaring"],
              "changed": ["the crest stands on both faces", "the stub tail carries the sting", "two-fold, no up: it rolls"],
              "vessel": "no hull is a pterosaur"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "feel": "Soaring: slow to answer, it holds its line on long sails, then the long fingers whip in."},
}
