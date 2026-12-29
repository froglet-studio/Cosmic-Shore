"""The Barn Owl: a great heart-shaped face with two round lamps in it, between two broad silent wings.

THE REAL ANIMAL (Tyto alba): a face that is a dish shaped like a heart, broad rounded wings barred across and slotted at the tip, a short square tail.
It quarters the ground on slow deep strokes and makes no sound.
THE HYPERSEA'S: N = 2, seen from above, and the face is turned flat to the same view, so one look shows the heart, both lamps, the wings and the tail.
(Until 2026-12-24 the dishes faced forward and the wings were bare lines: fresh judges read it as a rotifer.)

PRISMS: 7 on each wing + 2 round each side of the face + 1 sting = 19, the count it always had.
MOTION (science): slow deep strokes with long glides between them; the slotted tips bend up on the downstroke.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 34.0
STROKE = {"dir": [1, 0, 0], "amp": 11.0, "waves": 0.3, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 11.0]], girth=(0.5, 0.12), design="spar", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    # the face: half a heart, notched above and pointed below, with a round lamp in it and a short hooked bill between
    dish = K.grown(f"Dish{k}", None, [P(0.4, -2.4), P(0.3, 5.8), P(4.0, 9.8), P(9.0, 8.8), P(11.4, 4.2), P(10.4, -1.4), P(6.6, -6.6), P(0.5, -10.4)], girth=(1.4, 1.0), design="rib", section=2, step=2.0)
    ring = [P(5.7 - 3.1 * math.cos(th), 3.0 + 3.0 * math.sin(th)) for th in (2 * math.pi * i / 12 for i in range(13))]
    lamp = K.grown(f"Lamp{k}", f"Dish{k}", [K.along(dish, 0.12)[0]] + ring, girth=(1.5, 1.5), design="rib", section=2, step=1.6)
    bill = K.grown(f"Bill{k}", None, [P(0.5, -1.6), P(1.9, -1.4), P(1.5, -4.4), P(0.2, -7.0)], girth=(1.0, 0.4), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -8.4), P(6.6, -10.0), P(7.4, -16.0), P(5.6, -25.0), P(3.0, -LONG + 0.6)], girth=(0.9, 0.6), design="rib", section=2, step=2.4)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -9.6), U(10.0, -6.6), U(20.0, -4.0), U(29.0, -6.4), U(35.0, -11.0)], girth=(1.4, 0.6), design="rib", section=2, step=2.6, sway=STROKE)
    hem = [P(0.6, -22.0)]
    for j in range(5):                                                                          # a soft scalloped hem
        hem += [U(7.0 + 5.2 * j, -27.4 + 0.2 * j), U(10.2 + 5.2 * j, -25.6 + 0.2 * j)]
    rear = K.grown(f"Strake{k}", "Core", hem, girth=(0.8, 0.5), design="rib", section=2, step=2.6, sway=STROKE)
    limbs += [dish, lamp, bill, side, lead, rear]
    membranes += [K.web(lead, rear, 4)]
    for j, (r, z) in enumerate(((42.6, -15.0), (44.4, -20.6), (43.4, -25.6), (40.0, -29.0), (35.6, -30.0))):       # five broad round-ended fingers
        at = U(35.0 - 0.7 * j, -11.0 - 2.2 * j)
        n = math.hypot(at[0], at[1])
        limbs.append(K.grown(f"Plume{k}_{j}", f"Pinion{k}", [K.along(lead, 1.0)[0], at, U(0.5 * (n + r) + 1.2, 0.5 * (at[2] + z) + 1.3), U(r, z)], girth=(0.8, 0.5), design="rib", section=2, step=2.6, sway=STROKE))
        limbs.append(K.grown(f"Barb{k}_{j}", f"Plume{k}_{j}", [at, U(0.5 * (n + r) - 1.3, 0.5 * (at[2] + z) - 1.5), U(r - 0.8, z - 0.8)], girth=(0.4, 0.3), design="rib", section=2, step=2.8, sway=STROKE))
        membranes.append(K.web(f"Plume{k}_{j}", f"Barb{k}_{j}", 2))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 4.0), P(3.6, -LONG + 0.6), P(7.0, -LONG - 7.0), P(8.4, -LONG - 12.0), P(4.4, -LONG - 13.4), P(0.4, -LONG - 12.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.4)
    limbs.append(fan)
    prisms += K.plates(lead, (0.44, 0.62, 0.80), (0.5, 1.8, 3.8)) + K.plates(rear, (0.42, 0.64, 0.86), (0.5, 1.8, 3.8)) + K.plates(K.find(limbs, f"Plume{k}_1"), (0.86,), (0.5, 1.4, 3.4)) + K.plates(side, (0.42, 0.62), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 4), K.web("Bill0", "Bill1", 2)]
prisms.append(K.sting(tail, -LONG - 12.8, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}"] + [f"Barb{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the quartering flight: soft ribbons off the slotted tips.", grow=[("stream", "Plume{k}_2", 0.95, (0.4, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the talon in the dark: a curved claw off each wing.", grow=[("blade", "Strake{k}", 0.55, (0.1, 0.0, -1.0), 12.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old owl of the barn: braced, broad and still.", grow=[("prop", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "a white shape and no sound: threads trail from its wings.", grow=[("thread", "Plume{k}_3", 0.95, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "BarnOwl",
    "premise": "The silent one: a great heart of a face with two round lamps in it, between two broad soft wings. It is for the moment you find that it has been "
               "looking at you the whole time.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.4,
    "sway_hz": 0.42,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tyto alba (barn owl)", "kept": ["the heart-shaped face with two round lamps", "broad rounded wings with slotted tips", "a soft scalloped hem", "slow silent strokes"],
              "changed": ["either face is the owl", "a sting beyond its tail"], "vessel": "no hull is an owl"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 25.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 4.5, "speed_ease": 0.9,
                   "feel": "Slow, soft and soundless. It glides on and on, and it sees far ahead."},
}
