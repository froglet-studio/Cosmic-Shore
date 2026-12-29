"""The Penguin: a smooth bullet with two hard flippers.

THE REAL ANIMAL (Spheniscidae): it flies, under water. The flippers are stiff blades that beat like wings; the feet and the stub of a tail trail behind and steer.
THE HYPERSEA'S: N = 2, seen from above at full speed: a short beak, a bib round the crystal, a body widest behind the middle, swept flippers, two webbed feet.

PRISMS: 5 down the back + 3 on each flipper (6) + 1 on each foot (2) + 1 sting = 14.
MOTION (science): both flippers beat together; the body stays dead straight.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

BEAT = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.12, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -60.0]], girth=(1.8, 1.0), design="core", step=3.8)
tail = K.grown("Tail", "Core", [[0, 0, -60.0], [0, 0, -72.0], [0, 0, -84.0]], girth=(1.2, 0.15), design="spar", step=3.4)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.lifted(r, a, z, 0.22 * max(0.0, r - 11.0))
    beak = K.grown(f"Beak{k}", None, [P(1.2, 1.0), P(5.0, 1.4), P(4.2, 5.6), P(1.9, 9.0), P(1.2, 14.0), P(0.3, 18.6)], girth=(0.9, 0.5), design="rib", section=2, step=2.0)
    line = [(1.2, -1.6), (6.0, -1.0), (8.2, -7.0), (10.4, -16.0), (14.0, -30.0), (14.4, -41.0), (10.4, -53.0), (4.2, -61.0), (0.8, -63.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(0.8, -2.4)] + [P(*q) for q in line[1:-1]] + [P(0.8, -59.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.8)
    limbs += [beak, flank, K.keel(k, a, "Core", [(0.8, -2.4)] + line[1:-2] + [(0.8, -59.0)], 0.8)]
    bib = K.grown(f"Bib{k}", f"Flank{k}", [K.along(flank, 0.10)[0], P(5.4, -9.4), P(6.8, -17.0), P(9.6, -31.0), P(9.4, -43.0), P(5.6, -53.0)], girth=(0.7, 0.5), design="rib", section=2, step=3.0)
    limbs.append(bib)                                                                      # the line where the dark coat meets the white front
    root = K.along(flank, 0.27)[0]
    r0, z0 = K.rz(root)
    lead = K.grown(f"Flipper{k}", f"Flank{k}", [root, W(19.0, -14.0), W(29.0, -21.0), W(37.0, -33.0), W(41.0, -46.0)], girth=(1.8, 0.8), design="spar", section=2, step=3.0, sway=BEAT)
    rear = K.grown(f"Rear{k}", f"Flank{k}", [K.along(flank, 0.40)[0], W(19.0, -25.0), W(27.0, -33.0), W(35.0, -42.0), W(40.6, -47.4)], girth=(0.9, 0.5), design="spar", section=2, step=3.4, sway=BEAT)
    limbs += [lead, rear]
    membranes.append(K.web(lead, rear, 5))
    prisms += K.plates(lead, (0.36, 0.60, 0.82), (0.7, 2.6, 5.0))
    kick = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.3, "phase": math.pi * k}
    foot = K.grown(f"Heel{k}", f"Flank{k}", [K.along(flank, 0.90)[0], P(9.6, -64.0), P(11.4, -69.0)], girth=(1.4, 1.0), design="spar", section=2, step=2.4, sway=kick)
    toes = [K.grown(f"Toe{k}{j}", f"Heel{k}", [P(11.4, -69.0), P(*q)], girth=(0.9, 0.2), design="spar", section=2, sway=kick) for j, q in enumerate(((19.0, -73.0), (15.0, -79.0), (9.0, -78.6)))]
    limbs += [foot] + toes
    membranes += [K.web(toes[0], toes[1], 3), K.web(toes[1], toes[2], 3)]
    prisms += K.plates(foot, (0.70,), (0.6, 2.0, 3.4))
membranes += [K.web("Beak0", "Beak1", 5), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(core, (0.26, 0.42, 0.57, 0.72, 0.87), (1.0, 8.4, 4.6))
prisms.append(K.sting(tail, -83.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "a wake: ribbons off its flippers.", grow=[("stream", "Flipper{k}", 0.82, (1.0, 0.1, -0.7), 34.0)]),
    "Charge": K.form(limbs, N, "ice on the edge of a wing.", grow=[("blade", "Flipper{k}", 0.40, (0.6, 0.8, 0.6), 30.0)], bare=["Toe{k}0", "Toe{k}1", "Toe{k}2", "Bib{k}"]),
    "Mass": K.form(limbs, N, "the huddle: flipper braced to foot.", grow=[("prop", "Flipper{k}", 0.9, (1.0, -0.4, 0.0), 14.0)], struts=[("Rear{k}", 0.85, "Heel{k}", 0.8)]),
    "Space": K.form(limbs, N, "a voice picked out of ten thousand.", grow=[("thread", "Flipper{k}", 0.55, (1.0, 0.2, 0.5), 42.0), ("thread", "Toe{k}0", 0.96, (1.0, 0.0, -0.3), 34.0)]),
}


SPEC = {
    "species": "Penguin",
    "premise": "A smooth bullet with a short beak, two hard flippers and a pair of webbed feet for a rudder. It looks like nothing much until it moves.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.8,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spheniscidae (the penguins)", "kept": ["stiff swept flippers", "a bullet of a body", "a bib", "webbed feet for a rudder"],
              "changed": ["two identical faces", "a sting for a tail"], "vessel": "no hull is a penguin"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 6.0, "feel": "Fast, straight and very pleased about it."},
}
