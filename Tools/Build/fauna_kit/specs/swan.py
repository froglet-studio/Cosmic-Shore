"""The Swan: a front as long as its body, thin and even, a dark knob at the root of the bill, and heavy white wings.

THE REAL ANIMAL (Cygnus olor): it flies with the whole long front stretched out, the body a deep oval, the wings broad at the root and blunt at the end, the rods tucked under a short wedge.
THE HYPERSEA'S: N = 2, seen from above. The heart rides halfway up the long front.

PRISMS: 1 on the front edge and 2 on the rear feathers of each wing, 1 on each flank (8) + 1 sting = 9.
MOTION (science): slow, heavy, audible beats.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SET = 2, 52.0, 17.6                                                                     # SET: how far the body hangs behind the heart, which rides in the long front
ROW = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.35, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - SET)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - SET)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z - SET, h * r)
    neck = K.grown(f"Spear{k}", "Core", [P(0.6, -4.0), P(2.6, -3.0), P(1.9, 2.0), P(1.6, 9.0), P(1.6, 17.0), P(1.7, 21.0), P(2.9, 23.6), P(2.9, 26.4), P(1.8, 28.8), P(1.6, 31.0), P(1.3, 33.2), P(0.3, 34.0)],
                   girth=(0.9, 0.8), design="rib", section=2, step=1.8)
    mask = K.grown(f"Knob{k}", f"Spear{k}", [K.along(neck, 0.80)[0], P(1.5, 25.6), P(0.4, 25.8), P(0.4, 28.6), P(1.3, 28.8), K.along(neck, 0.88)[0]], girth=(1.7, 1.7), design="rib", section=2, step=1.0)
    lamp = K.grown(f"Lamp{k}", f"Spear{k}", [K.along(neck, 0.74)[0], P(1.9, 24.8), P(1.2, 24.0), P(1.6, 23.0), P(2.4, 23.4)], girth=(1.0, 1.0), design="rib", section=2, step=0.8)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -3.4), P(4.4, -6.0), P(7.6, -12.0), P(8.2, -19.0), P(6.6, -27.0), P(4.2, -33.0), P(0.6, SET - LONG + 0.4)], girth=(1.2, 0.9), design="rib", section=2, step=2.4)
    limbs += [neck, mask, lamp, side]
    lead = K.grown(f"Spar{k}", "Core", [P(0.6, -8.6), U(12.0, -5.6), U(24.0, -3.6), U(36.0, -8.0), U(45.0, -13.0)], girth=(1.5, 0.6), design="rib", section=2, step=3.2, sway=ROW)
    hem = [P(0.6, -25.0)]
    for j in range(6):
        hem += [U(7.0 + 6.0 * j, -27.0 + 0.3 * j), U(11.6 + 6.0 * j, -25.4 + 0.4 * j)]
    vein = K.grown(f"Vein{k}", "Core", hem + [U(43.0, -23.6)], girth=(0.8, 0.4), design="rib", section=2, step=2.8, sway=ROW)
    limbs += [lead, vein]
    membranes.append(K.web(lead, vein, 4))
    for j, (r, z) in enumerate(((49.6, -16.4), (50.8, -19.6), (50.0, -22.8), (47.8, -25.4), (44.8, -27.0))):      # five open fingers
        at = U(45.0 - 0.5 * j, -13.0 - 2.4 * j)
        root, rear = f"Spar{k}", K.along(lead, 1.0)[0]
        limbs.append(K.grown(f"Plume{k}_{j}", root, [rear, at, U(0.5 * (at[0] ** 2 + at[1] ** 2) ** 0.5 + 0.5 * r, 0.5 * (at[2] + SET + z) + 0.6), U(r, z)], girth=(0.8, 0.45), design="rib", section=2, step=2.8, sway=ROW))
        limbs.append(K.grown(f"Barb{k}_{j}", f"Plume{k}_{j}", [at, U(0.5 * (at[0] ** 2 + at[1] ** 2) ** 0.5 + 0.5 * r - 0.8, 0.5 * (at[2] + SET + z) - 1.6), U(r, z)], girth=(0.4, 0.3), design="rib", section=2, step=3.0, sway=ROW))
        membranes.append(K.web(f"Plume{k}_{j}", f"Barb{k}_{j}", 2))
    prisms += K.plates(lead, (0.62,), (0.5, 1.8, 4.4)) + K.plates(vein, (0.36, 0.72), (0.5, 1.8, 4.0))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, SET - LONG + 5.0), P(4.2, SET - LONG + 1.0), P(5.4, SET - LONG - 5.0), P(3.0, SET - LONG - 9.0), P(0.4, SET - LONG - 11.0)], girth=(0.9, 0.6), design="rib", section=2, step=2.2)
    limbs.append(fan)
    prisms += K.plates(side, (0.52,), (0.6, 1.9, 3.8))
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.7, 0.2), design="spar", step=2.4)
limbs.append(tail)
prisms.append(K.sting(tail, -LONG - 13.6, 5.0))
membranes += [K.web("Knob0", "Knob1", 2), K.web("Side0", "Side1", 4), K.web("Fan0", "Fan1", 4)]
SKIN = ["Knob{k}", "Lamp{k}", "Vein{k}", "Side{k}", "Fan{k}"] + [f"Barb{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "running on the water, and then not on it.", grow=[("stream", "Spar{k}", 0.97, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "wings up. It was you who came near the nest.", grow=[("blade", "Fan{k}", 0.6, (1.0, 0.0, -0.6), 9.0)], thorns=["Spar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "at rest, a white hill on the lake.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.5), 8.0)]),
    "Space": K.form(limbs, N, "very high, two by two, and singing with its wings.", grow=[("thread", "Plume{k}_1", 0.97, (1.0, 0.0, -0.2), 26.0)]),
}
SPEC = {
    "species": "Swan",
    "premise": "A front as long as its body, stretched out thin and even, and heavy white wings you can hear. It is for the whole water going quiet.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.5,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cygnus olor (mute swan)", "kept": ["the very long even front", "the dark knob over the bill", "broad blunt wings", "the short wedge behind"],
              "changed": ["a sting past the wedge", "two identical faces, no up"], "vessel": "no hull is a swan"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "Heavy to get going, then nothing stops it. It leans into wide slow turns."},
}
