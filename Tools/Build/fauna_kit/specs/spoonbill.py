"""The Spoonbill: a straight front that ends in a flat round spoon, on broad white wings.

THE REAL ANIMAL (Platalea leucorodia): it flies as a crane does, neck out and rods behind, but beats faster and glides, and the bill is a long flat strap that opens into a disc.
THE HYPERSEA'S: N = 2, seen from above. The heart rides halfway up the long front.

PRISMS: 1 on the front edge and 2 on the rear feathers of each wing (6) + a sting on each trailing rod (2) = 8.
MOTION (science): four or five quick beats and a glide.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SET = 2, 43.0, 14.0                                                                     # SET: how far the body hangs behind the heart, which rides in the long front
ROW = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.35, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - SET)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - SET)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z - SET, h * r)
    neck = K.grown(f"Spear{k}", "Core", [P(0.6, -3.0), P(2.8, -1.6), P(2.2, 2.0), P(1.6, 6.0), P(1.6, 9.6), P(2.9, 11.6), P(2.7, 14.0), P(1.5, 16.0), P(1.2, 19.0), P(1.3, 22.4), P(3.2, 25.4), P(4.1, 28.6),
                   P(3.0, 31.0), P(0.3, 32.0)], girth=(0.9, 0.7), design="rib", section=2, step=1.5)
    nail = K.grown(f"Nail{k}", f"Spear{k}", [K.along(neck, 0.99)[0], P(1.6, 30.6), P(2.4, 28.4), P(1.5, 25.8), P(0.3, 24.6)], girth=(0.8, 0.7), design="rib", section=2, step=1.3)
    lamp = K.grown(f"Lamp{k}", f"Spear{k}", [K.along(neck, 0.40)[0], P(2.0, 13.4), P(1.2, 12.6), P(1.4, 11.4), P(2.4, 11.6)], girth=(0.8, 0.8), design="rib", section=2, step=0.8)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -2.4), P(3.4, -6.0), P(4.8, -12.0), P(4.4, -20.0), P(3.0, -26.0), P(2.4, SET - LONG + 0.4)], girth=(0.9, 0.5), design="rib", section=2, step=2.6)
    limbs += [neck, nail, lamp, side]
    lead = K.grown(f"Spar{k}", "Core", [P(0.6, -7.6), U(12.0, -5.6), U(24.0, -4.6), U(37.0, -8.0), U(46.0, -11.0)], girth=(1.5, 0.6), design="rib", section=2, step=3.2, sway=ROW)
    hem = [P(0.6, -20.0)]
    for j in range(6):
        hem += [U(7.0 + 6.0 * j, -21.4 - 0.5 * j), U(11.6 + 6.0 * j, -20.0 - 0.5 * j)]
    vein = K.grown(f"Vein{k}", "Core", hem + [U(44.0, -22.0)], girth=(0.8, 0.4), design="rib", section=2, step=2.8, sway=ROW)
    limbs += [lead, vein]
    membranes.append(K.web(lead, vein, 4))
    for j, (r, z) in enumerate(((56.0, -14.0), (56.6, -18.6), (54.6, -23.0), (51.0, -26.6), (46.0, -28.4))):      # five open fingers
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
SKIN = ["Nail{k}", "Lamp{k}", "Vein{k}", "Side{k}", "Fan{k}"] + [f"Barb{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "across the flats at first light.", grow=[("stream", "Spar{k}", 0.97, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "every crest on the island is up.", grow=[("blade", "Fan{k}", 0.6, (1.0, 0.0, -0.6), 9.0)], thorns=["Spar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "asleep on one rod, spoon under a wing.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.5), 8.0)]),
    "Space": K.form(limbs, N, "in a long line, very high, going south.", grow=[("thread", "Plume{k}_1", 0.97, (1.0, 0.0, -0.2), 26.0)]),
}
SPEC = {
    "species": "Spoonbill",
    "premise": "A long straight front that opens into a flat round spoon, and white wings behind it. It is for feeling about in the dark water and finding something.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 18.2,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Platalea leucorodia (Eurasian spoonbill)", "kept": ["the bill that opens into a disc", "neck straight ahead", "legs trailing"],
              "changed": ["the two legs end in stings", "two identical faces, no up"], "vessel": "no hull is a spoonbill"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "A few quick beats and a glide. It turns wider than you expect, spoon first."},
}
