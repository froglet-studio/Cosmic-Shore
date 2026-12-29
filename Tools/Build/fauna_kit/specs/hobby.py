"""The Hobby: a small falcon, all sickle wings, with a dark drop under each lamp and streaks down its front.

THE REAL ANIMAL (Falco subbuteo): long narrow wings swept like a swift's, a dark hood with a drop on each cheek, a short hooked bill, a plain square-ended tail; it takes dragonflies out of the air and eats them on the wing.
THE HYPERSEA'S: N = 2, seen from above. It was a three-sided sketch; it keeps its seven prisms.

PRISMS: 2 on the front edge and 1 on the rear hem, a side (6) + 1 sting = 7.
MOTION (science): stiff quick beats from the wrist, then a stoop with the wings half shut.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 31.0
STROKE = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.35, "pow": 1.6}
SWING = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.6, "pow": 1.8}


def loop(r, z, rr, rz, n=8):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 23.0]], girth=(0.6, 0.2), design="spar", step=2.6, sway=SWING)
limbs, membranes, prisms = [tail], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.14, a=a: K.lifted(r, a, z, h * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 7.4), P(2.4, 6.6), P(4.4, 3.4), P(4.8, -0.6), P(4.0, -5.0), P(3.6, -8.0)], (1.2, 1.0), 1.6)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.46)[0], P(1.8, 8.4), P(1.1, 10.4), P(0.3, 11.6)], (1.1, 0.8), 1.0)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.60)[0]] + [P(*q) for q in loop(2.8, 3.2, 1.0, 1.1)], (1.1, 1.1), 0.8)
    drop = rib(f"Drop{k}", f"Crown{k}", [K.along(crown, 0.68)[0], P(3.4, 1.4), P(2.6, -0.6), P(3.0, -3.6), P(4.0, -1.0), P(4.4, 1.4)], (1.7, 1.6), 1.0)
    side = rib(f"Side{k}", "Core", [P(0.6, -7.0), P(5.0, -9.0), P(6.2, -14.0), P(5.0, -22.0), P(3.0, -LONG + 0.6)], (1.1, 0.8), 2.1)
    lead = rib(f"Pinion{k}", "Core", [P(0.6, -9.4), U(7.0, -6.0), U(14.0, -2.4), U(19.0, -3.2), U(28.0, -11.0), U(37.0, -22.0), U(43.0, -33.0)], (1.5, 0.5), 2.6, sway=STROKE)
    hem = [P(0.6, -21.0)]
    for r, z in ((7.0, -18.6), (12.0, -16.6), (17.0, -16.4), (22.0, -18.4), (27.0, -21.4), (32.0, -25.4), (37.0, -29.6)):
        hem += [U(r, z - 2.0), U(r + 2.4, z - 0.8)]
    rear = rib(f"Strake{k}", "Core", hem + [U(42.6, -33.6)], (0.9, 0.5), 2.6, sway=STROKE)
    limbs += [crown, bill, lamp, drop, side, lead, rear]
    membranes.append(K.web(lead, rear, 4))
    for j in range(4):                                                             # streaks down the front
        z = -11.4 - 4.0 * j
        limbs.append(rib(f"Streak{k}_{j}", "Core", [P(0.4, z + 0.6), P(2.0 + 0.7 * (j % 2), z), P(2.2 + 0.7 * (j % 2), z - 2.6)], (1.5, 1.0), 1.4))
    fan = rib(f"Fan{k}", "Core", [P(0.6, -LONG + 4.0), P(3.0, -LONG), P(4.4, -LONG - 9.0), P(5.2, -LONG - 20.0), P(3.0, -LONG - 21.4), P(0.3, -LONG - 21.8)], (0.9, 0.6), 2.4)
    limbs.append(fan)
    for j in range(3):                                                             # the bars across the tail
        z = -LONG - 7.0 - 5.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Tail", [P(0.3, z), P(2.4, z - 0.3), P(4.2 + 0.4 * j, z - 0.8)], (1.4, 1.4), 1.6))
    prisms += K.plates(lead, (0.42, 0.72), (0.5, 1.7, 3.8)) + K.plates(rear, (0.50,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 23.0], [0, 0, -LONG - 26.6]], girth=(0.3, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
prisms.append(K.sting(tip, -LONG - 26.2, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Crown{k}", "Bill{k}", "Lamp{k}", "Drop{k}", "Fan{k}"] + [f"Streak{{k}}_{j}" for j in range(4)] + [f"Hoop{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "dusk over the water, and the dragonflies are out.", grow=[("stream", "Pinion{k}", 0.97, (0.4, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "wings half shut, straight down.", grow=[("blade", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 9.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fed, and eating the last of it as it flies.", grow=[("prop", "Strake{k}", 0.30, (0.1, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "a sickle against the evening, a long way up.", grow=[("thread", "Strake{k}", 0.80, (0.4, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Hobby",
    "premise": "All sickle wings, with a dark drop under each lamp. It is for taking one thing out of a cloud of them, and eating it without landing.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Falco subbuteo (Eurasian hobby, a small falcon)", "kept": ["long swept sickle wings", "the hood and the cheek drop", "streaks down the front", "a plain barred tail"],
              "changed": ["a sting past the end of the tail", "two identical faces, no up"], "vessel": "no hull is a falcon"},
    "possession": {"top_speed": 46.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 6.6, "speed_ease": 2.0, "feel": "Quick, thin and exact. Fold it and it falls like a thrown knife."},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
}
