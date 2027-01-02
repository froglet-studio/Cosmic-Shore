"""The Owl: two great round lamps under two tufts, on a round body with its wings folded.

THE REAL ANIMAL (Bubo, the horned owls): tufts that stand up from the brow like horns, lamps as large as ours, a barred breast, folded wings that
close round the body, and strong toes over the branch.
THE HYPERSEA'S: N = 2, seen from above and sitting, though there is nothing to sit on. The Barn Owl is the one in flight.
(Until 2026-12-24 this was four soft lobes round a dish: a flower, not an owl.)

PRISMS: 3 down each folded wing + 1 on each side of the breast + 1 sting = 9, the count it always had.
MOTION (science): it turns, and it settles its wings. Then nothing for a long time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
SETTLE = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.5, 0.12), design="spar", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.2, a=a: K.lifted(r, a, z, h * r)
    brow = K.grown(f"Brow{k}", None, [P(0.4, -1.8), P(0.4, 3.8), P(4.0, 6.0), P(9.6, 11.8), P(10.4, 6.6), P(11.0, 1.0), P(9.6, -5.0), P(5.4, -8.6), P(0.5, -9.4)], girth=(1.4, 1.0), design="rib", section=2, step=2.0)
    for name, r0, n, g in (("Lamp", 3.5, 12, 1.4), ("Core_glow", 1.5, 8, 0.9)):
        ring = [P(5.1 - r0 * math.cos(th), 1.2 + r0 * math.sin(th)) for th in (2 * math.pi * i / n for i in range(n + 1))]
        if name == "Lamp":
            lamp = K.grown(f"Lamp{k}", f"Brow{k}", [K.along(brow, 0.07)[0]] + ring, girth=(g, g), design="rib", section=2, step=1.6)
        else:
            glow = K.grown(f"Glow{k}", f"Lamp{k}", [K.along(lamp, 0.14)[0]] + ring, girth=(g, g), design="rib", section=2, step=1.2)
    bill = K.grown(f"Bill{k}", None, [P(0.5, -1.4), P(1.7, -1.6), P(1.4, -4.6), P(0.2, -7.0)], girth=(1.0, 0.4), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -9.8), P(8.0, -11.6), P(10.4, -18.0), P(10.0, -26.0), P(6.6, -34.0), P(0.5, -37.6)], girth=(1.0, 0.8), design="rib", section=2, step=2.2)
    fold = K.grown(f"Pinion{k}", "Core", [P(0.6, -9.6), P(8.6, -9.4), U(14.6, -13.0), U(17.0, -21.0), U(15.4, -31.0), U(10.6, -42.0)], girth=(1.3, 0.6), design="rib", section=2, step=2.4, sway=SETTLE)
    hem = [P(8.6, -11.8), U(11.6, -16.6), U(12.0, -23.0)]
    hem += [U(13.0, -26.0), U(10.6, -28.4), U(12.4, -31.6), U(9.8, -33.8), U(11.6, -37.0), U(10.6, -42.0)]
    inner = K.grown(f"Strake{k}", f"Side{k}", [K.along(side, 0.22)[0]] + hem[1:], girth=(0.7, 0.5), design="rib", section=2, step=2.0, sway=SETTLE)
    limbs += [brow, lamp, glow, bill, side, fold, inner]
    membranes += [K.web(fold, inner, 3)]
    for j, (z, w) in enumerate(((-15.4, 7.4), (-20.6, 8.2), (-25.8, 7.4), (-30.8, 5.0))):                    # the barred breast: rows of small scallops
        bar = [P(0.5, z)]
        for i in range(3):
            bar += [P(w * (i + 0.5) / 3, z - 2.0), P(w * (i + 1) / 3, z)]
        limbs.append(K.grown(f"Bar{k}_{j}", "Core", bar, girth=(0.8, 0.5), design="rib", section=2, step=1.6))
    for j, (r, z) in enumerate(((2.2, -44.6), (4.8, -45.4), (7.2, -43.8))):                                       # toes
        limbs.append(K.grown(f"Claw{k}_{j}", f"Side{k}", [K.along(side, 0.84)[0], P(4.6 + 0.9 * (j - 1), -40.4), P(r, z)], girth=(1.2, 0.3), design="spar", section=2, step=2.0))
    fan = K.grown(f"Fan{k}", "Core", [P(0.5, -37.6), P(2.4, -40.0), P(4.2, -47.0), P(3.8, -51.0), P(0.4, -51.8)], girth=(0.8, 0.5), design="rib", section=2, step=2.4)
    limbs.append(fan)
    prisms += K.plates(fold, (0.42, 0.60, 0.80), (0.5, 1.8, 3.8)) + K.plates(side, (0.62,), (0.5, 1.6, 3.4))
membranes += [K.web("Fan0", "Fan1", 3)]
membranes.append(K.web(f"Side0", f"Side1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 12.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the slow turn: ribbons off its folded wings.", grow=[("stream", "Pinion{k}", 0.97, (0.4, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "disturbed: a curved claw off each shoulder.", grow=[("blade", "Pinion{k}", 0.55, (0.9, 0.0, -0.7), 11.0)], thorns=["Pinion{k}"], bare=["Side{k}", "Strake{k}"]),
    "Mass": K.form(limbs, N, "the one that has not moved since you came: braced and square.", grow=[("prop", "Pinion{k}", 0.42, (1.0, 0.0, -0.3), 8.0)]),
    "Space": K.form(limbs, N, "two lamps, far off: threads hang from its wings.", grow=[("thread", "Pinion{k}", 0.97, (0.3, 0.0, -1.0), 30.0)]),
}


SPEC = {
    "species": "Owl",
    "premise": "Two great round lamps under two tufts, on a round body with its wings folded. It is for the moment you see that the thing in the dark has been awake all along.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.8,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bubo (horned owls)", "kept": ["two great round lamps", "tufts like horns", "the barred breast", "folded wings", "toes over a branch"],
              "changed": ["it sits on nothing", "a sting beyond its tail"], "vessel": "no hull is an owl"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.9,
                   "feel": "Slow, soft and soundless. It turns to look first, and goes after."},
}
