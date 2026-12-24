"""The Pelican: a bill as long as its body with a full pouch slung under it, on wide slotted wings.

THE REAL ANIMAL (Pelecanus): the longest bill of any bird, a bag of skin that opens along the whole of it, a small round crown, a neck folded away,
and broad heavy wings that hold it up for hours.
THE HYPERSEA'S: N = 2, seen from above. The bag swells to both sides of the bill, and the crystal is what it has caught.

PRISMS: 4 down the front edge, 3 down the hem, 1 finger, 1 flank = 9 a side, + 1 sting = 19.
MOTION (science): a few slow strokes, then a long flat glide; the bag trembles.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 54.0
STROKE = {"dir": [1, 0, 0], "amp": 11.0, "waves": 0.3, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.5, 0.12), design="spar", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.14, a=a: K.lifted(r, a, z, h * r)
    bill = K.grown(f"Bill{k}", None, [P(1.6, -1.6), P(1.5, 6.0), P(1.3, 12.0), P(0.9, 15.6), P(0.2, 14.6)], girth=(1.2, 0.7), design="rib", section=2, step=2.0)
    gape = K.grown(f"Gape{k}", f"Bill{k}", [P(1.6, -1.6), P(1.8, -7.0), P(1.9, -13.0)], girth=(1.2, 1.0), design="rib", section=2, step=2.0)
    bag = K.grown(f"Bag{k}", f"Bill{k}", [P(1.2, 12.4), P(3.4, 8.8), P(6.6, 3.0), P(8.0, -3.4), P(6.4, -9.6), P(2.4, -13.4)], girth=(0.9, 0.9), design="rib", section=2, step=2.0)
    crown = K.grown(f"Crown{k}", "Core", [P(0.6, -13.0), P(4.2, -13.8), P(5.2, -17.0), P(3.8, -20.6), P(2.0, -23.4), P(2.0, -28.0)], girth=(1.2, 0.8), design="rib", section=2, step=1.8)
    ring = [P(2.9 - 1.1 * math.cos(th), -16.6 + 1.1 * math.sin(th)) for th in (2 * math.pi * i / 8 for i in range(9))]
    lamp = K.grown(f"Lamp{k}", "Core", [P(0.7, -16.6)] + ring, girth=(0.8, 0.8), design="rib", section=2, step=0.8)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -25.4), P(6.4, -28.6), P(7.8, -35.0), P(6.4, -45.0), P(3.4, -LONG + 0.4)], girth=(1.0, 0.6), design="rib", section=2, step=2.4)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -27.0), U(11.0, -22.6), U(22.0, -20.0), U(34.0, -23.0), U(44.0, -29.0)], girth=(1.5, 0.6), design="rib", section=2, step=2.8, sway=STROKE)
    hem = [P(0.6, -43.0)]
    for j in range(6):
        hem += [U(8.0 + 5.8 * j, -44.6 + 0.4 * j), U(11.0 + 5.8 * j, -42.6 + 0.4 * j)]
    rear = K.grown(f"Strake{k}", "Core", hem, girth=(0.8, 0.5), design="rib", section=2, step=2.8, sway=STROKE)
    limbs += [bill, gape, bag, crown, lamp, side, lead, rear]
    membranes += [K.web(lead, rear, 4)]
    for j, (r, z) in enumerate(((54.0, -35.0), (55.0, -40.6), (53.4, -45.4), (50.0, -48.4))):
        at = U(44.0 - 0.9 * j, -29.0 - 2.7 * j)
        n = math.hypot(at[0], at[1])
        limbs.append(K.grown(f"Plume{k}_{j}", f"Pinion{k}", [K.along(lead, 1.0)[0], at, U(0.5 * (n + r) + 1.2, 0.5 * (at[2] + z) + 1.3), U(r, z)], girth=(0.8, 0.5), design="rib", section=2, step=2.6, sway=STROKE))
        limbs.append(K.grown(f"Barb{k}_{j}", f"Plume{k}_{j}", [at, U(0.5 * (n + r) - 1.3, 0.5 * (at[2] + z) - 1.5), U(r - 0.8, z - 0.8)], girth=(0.4, 0.3), design="rib", section=2, step=2.8, sway=STROKE))
        membranes.append(K.web(f"Plume{k}_{j}", f"Barb{k}_{j}", 2))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 4.0), P(3.6, -LONG + 0.6), P(6.6, -LONG - 5.0), P(6.8, -LONG - 9.0), P(3.6, -LONG - 10.8), P(0.4, -LONG - 10.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.4)
    limbs.append(fan)
    prisms += K.plates(lead, (0.30, 0.48, 0.66, 0.84), (0.5, 1.8, 4.0)) + K.plates(rear, (0.42, 0.64, 0.86), (0.5, 1.8, 4.0)) + K.plates(K.find(limbs, f"Plume{k}_1"), (0.86,), (0.5, 1.4, 3.4)) + K.plates(side, (0.50,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3), K.web("Bag0", "Bag1", 3)]
prisms.append(K.sting(tail, -LONG - 10.6, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}"] + [f"Barb{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the long glide home: ribbons off the wide fingers.", grow=[("stream", "Plume{k}_1", 0.95, (0.4, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the plunge: a curved claw off each hem.", grow=[("blade", "Strake{k}", 0.55, (0.1, 0.0, -1.0), 12.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the full bag: braced, broad and slow.", grow=[("prop", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "one of a far line of them: threads trail from its hems.", grow=[("thread", "Plume{k}_2", 0.95, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Pelican",
    "premise": "A bill as long as its body, with a full bag slung under it. It is for the pleasure of a thing that looks absurd until it opens its wings.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pelecanus (pelicans)", "kept": ["the great bill and its bag", "the small round crown", "broad slotted wings", "strokes, then a long glide"],
              "changed": ["the bag swells to both sides", "the crystal is its catch", "a sting beyond its tail"], "vessel": "no hull is a pelican"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 0.8,
                   "feel": "A few heavy strokes and then nothing but glide. It scoops: whatever is in front of the bill is in the bag."},
}
