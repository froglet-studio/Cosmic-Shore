"""Crane: the long line of the migrating V, a spear held out ahead, two rods trailing behind and broad fingered wings rowing between them.

THE REAL ANIMAL (Grus): in the air a crane is a cross: a straight thin front half as long as its wing is wide, a small oval of a body, both rods held together
behind and past the tail; the wings are planks, as broad at the end as at the root, and end in open fingers.
THE HYPERSEA'S: N = 2, seen from above. The heart rides halfway up the long front.

PRISMS: 1 on the front edge and 2 on the rear feathers of each wing (6) + a sting on each trailing rod (2) = 8.
MOTION (science): slow deep beats, the fingers bending last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SET = 2, 43.0, 9.0                                                                     # SET: how far the body hangs behind the heart, which rides in the long front
ROW = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.35, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - SET)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - SET)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z - SET, h * r)
    neck = K.grown(f"Spear{k}", "Core", [P(0.6, -3.0), P(3.0, -2.0), P(2.4, 2.0), P(1.6, 7.0), P(1.5, 14.0), P(1.4, 17.0), P(2.3, 19.0), P(2.0, 21.0), P(0.9, 22.4), P(0.2, 27.0)], girth=(0.6, 0.25), design="rib", section=2, step=1.7)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -2.4), P(3.4, -6.0), P(5.0, -13.0), P(4.4, -23.0), P(3.0, -30.0), P(2.4, SET - LONG + 0.4)], girth=(0.9, 0.5), design="rib", section=2, step=2.6)
    limbs += [neck, side]
    lead = K.grown(f"Spar{k}", "Core", [P(0.6, -7.6), U(12.0, -5.6), U(24.0, -4.6), U(37.0, -8.0), U(46.0, -11.0)], girth=(1.5, 0.6), design="rib", section=2, step=3.2, sway=ROW)
    hem = [P(0.6, -20.0)]
    for j in range(6):
        hem += [U(7.0 + 6.0 * j, -21.4 - 0.5 * j), U(11.6 + 6.0 * j, -20.0 - 0.5 * j)]
    vein = K.grown(f"Vein{k}", "Core", hem + [U(44.0, -22.0)], girth=(0.8, 0.4), design="rib", section=2, step=2.8, sway=ROW)
    limbs += [lead, vein]
    membranes.append(K.web(lead, vein, 4))
    for j, (r, z) in enumerate(((57.0, -12.0), (60.0, -17.4), (59.0, -23.0), (55.0, -28.0), (49.0, -30.6))):      # five open fingers
        at = U(46.0 - 0.5 * j, -11.0 - 2.7 * j)
        root, rear = f"Spar{k}", K.along(lead, 1.0)[0]
        limbs.append(K.grown(f"Plume{k}_{j}", root, [rear, at, U(0.5 * (at[0] ** 2 + at[1] ** 2) ** 0.5 + 0.5 * r, 0.5 * (at[2] + SET + z) + 0.6), U(r, z)], girth=(0.8, 0.45), design="rib", section=2, step=2.8, sway=ROW))
        limbs.append(K.grown(f"Barb{k}_{j}", f"Plume{k}_{j}", [at, U(0.5 * (at[0] ** 2 + at[1] ** 2) ** 0.5 + 0.5 * r - 0.8, 0.5 * (at[2] + SET + z) - 1.6), U(r, z)], girth=(0.4, 0.3), design="rib", section=2, step=3.0, sway=ROW))
        membranes.append(K.web(f"Plume{k}_{j}", f"Barb{k}_{j}", 2))
    prisms += K.plates(lead, (0.62,), (0.5, 1.8, 4.4)) + K.plates(vein, (0.36, 0.72), (0.5, 1.8, 4.0))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, SET - LONG + 5.0), P(3.4, SET - LONG), P(5.2, SET - LONG - 8.0), P(2.0, SET - LONG - 9.6)], girth=(0.7, 0.4), design="rib", section=2, step=2.4)
    rod = K.grown(f"Shank{k}", "Core", [P(0.6, SET - LONG + 1.0), P(1.4, SET - LONG - 8.0), P(1.6, SET - LONG - 18.0), P(2.2, SET - LONG - 30.0)], girth=(1.0, 0.4), design="spar", section=2, step=3.0)
    limbs += [fan, rod]
    prisms.append({"name": f"Sting{k}", "spindle": f"Shank{k}", "kind": "danger", "role": "stinger", "at": K.along(rod, 1.0)[0], "size": [0.5, 0.5, 5.0], "axis": [0.0, 0.0, -1.0]})
membranes += [K.web("Spear0", "Spear1", 2), K.web("Side0", "Side1", 4), K.web("Fan0", "Fan1", 4)]
SKIN = ["Vein{k}", "Side{k}", "Fan{k}"] + [f"Barb{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the first cold morning, already gone.", grow=[("stream", "Spar{k}", 0.97, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the dance before the journey.", grow=[("blade", "Fan{k}", 0.6, (1.0, 0.0, -0.6), 9.0)], thorns=["Spar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "standing guard on one rod.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.5), 8.0)]),
    "Space": K.form(limbs, N, "over the highest mountains, and on.", grow=[("thread", "Plume{k}_1", 0.97, (1.0, 0.0, -0.2), 26.0)]),
}
SPEC = {
    "species": "Crane",
    "premise": "The long line of the migrating V: neck ahead, legs behind, broad slotted wings rowing slowly. The feeling "
               "is distance - it is going somewhere far and does not stop.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 18.2,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "cranes, storks, herons in flight", "kept": ["neck straight ahead", "legs trailing", "broad fingered wingtips"],
              "changed": ["the two legs end in stings", "two identical faces, no up"],
              "vessel": "no hull is a crane"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "A long steady migrant: it holds its line, turns wide, and rows on with slow deep beats."},
}
