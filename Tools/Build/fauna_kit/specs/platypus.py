"""The Platypus: a wide flat bill, four webbed paddles and a broad tail.

THE REAL ANIMAL (Ornithorhynchus anatinus): it closes its eyes under water and hunts with its bill, which feels the current in a muscle. It rows with the fore
paddles and steers with the hind, and its tail is a flat store of fat.
THE HYPERSEA'S: N = 2, seen from above. The bill is the widest thing in front, the fore paddles are fans, the tail is a plate.

PRISMS: 4 down the back + 1 on each fore limb (2) + 1 on each hind limb (2) + 4 on the tail + 1 sting = 13.
MOTION (science): the fore paddles row by turns; the tail hardly moves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

BEAT = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.3, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -42.0]], girth=(1.6, 1.0), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -42.0], [0, 0, -60.0], [0, 0, -88.0]], girth=(0.8, 0.15), design="spar", step=3.8, sway=BEAT)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 7.0), 17.0, 3.0, 6.0))
    bill = K.grown(f"Bill{k}", None, [P(1.2, 1.2), P(4.6, 1.6), P(5.0, 5.0), P(8.2, 9.0), P(9.0, 14.0), P(6.4, 18.6), P(0.3, 20.0)], girth=(0.9, 0.6), design="rib", section=2, step=2.2)
    lip = K.grown(f"Lip{k}", None, [K.lifted(0.0, a, 1.4, 1.2), K.lifted(0.0, a, 6.0, 2.0), K.lifted(0.0, a, 14.0, 1.4), K.lifted(0.0, a, 19.6, 0.2)], girth=(0.5, 0.3), design="rib", section=2, step=2.8)
    line = [(1.2, -2.0), (6.6, -1.0), (8.6, -6.0), (9.4, -16.0), (10.6, -27.0), (8.4, -36.0), (3.6, -41.4)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.8, 0.5), design="rib", section=2, step=2.8)
    limbs += [bill, lip, flank, K.keel(k, a, "Core", line, 0.7)]
    for tag, t, wrist, toes, phase in (("Fore", 0.26, (15.0, -8.0), ((21.0, 1.0), (26.0, -3.0), (28.0, -9.5), (26.0, -16.0)), 0.0), ("Hind", 0.74, (15.6, -34.0), ((23.0, -33.0), (24.6, -39.0), (22.6, -45.0)), 1.8)):
        row = {"dir": [0, 0, 1], "amp": 4.4 if tag == "Fore" else 2.6, "waves": 0.2, "phase": math.pi * k + phase}
        limb = K.grown(f"{tag}{k}", f"Flank{k}", [K.along(flank, t)[0], L((K.rz(K.along(flank, t)[0])[0] + wrist[0]) / 2, (K.rz(K.along(flank, t)[0])[1] + wrist[1]) / 2), L(*wrist)], girth=(2.0, 1.4), design="spar", section=2, step=2.6, sway=row)
        limbs.append(limb)
        rays = [K.grown(f"{tag}Ray{k}{j}", f"{tag}{k}", [L(*wrist), L((wrist[0] + q[0]) / 2, (wrist[1] + q[1]) / 2), L(*q)], girth=(0.8, 0.3), design="spar", section=2, step=2.8, sway=row) for j, q in enumerate(toes)]
        limbs += rays
        membranes += [K.web(rays[j], rays[j + 1], 3) for j in range(len(rays) - 1)]
        prisms += K.plates(limb, (0.62,), (0.6, 1.9, 3.6))
    slab = [(1.0, -43.0), (6.4, -47.0), (8.8, -56.0), (9.0, -66.0), (6.6, -75.0), (0.6, -80.0)]
    paddle = K.grown(f"Paddle{k}", "Core", [P(0.6, -42.0)] + [P(*q) for q in slab], girth=(0.9, 0.5), design="rib", section=2, step=2.8, sway=BEAT)
    limbs.append(paddle)
membranes += [K.web("Bill0", "Lip0", 4), K.web("Lip0", "Bill1", 4), K.web("Bill1", "Lip1", 4), K.web("Lip1", "Bill0", 4), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3), K.web("Paddle0", "Paddle1", 8)]
prisms += K.plates(core, (0.32, 0.50, 0.68, 0.86), (1.0, 7.0, 3.6)) + K.plates(tail, (0.16, 0.32, 0.48, 0.64), (0.8, 7.0, 3.6))
prisms.append(K.sting(tail, -87.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "off down the creek: ribbons off its hind paddles.", grow=[("stream", "HindRay{k}2", 0.96, (0.9, 0.1, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "it does have a spur: one at each hind limb.", grow=[("blade", "Hind{k}", 0.80, (1.0, 0.6, 0.2), 30.0)], bare=["ForeRay{k}1", "ForeRay{k}2", "HindRay{k}1", "Lip{k}"]),
    "Mass": K.form(limbs, N, "a winter's fat: paddles braced to the tail.", grow=[("prop", "ForeRay{k}2", 0.9, (1.0, -0.3, 0.0), 18.0)], struts=[("HindRay{k}2", 0.8, "Paddle{k}", 0.5)]),
    "Space": K.form(limbs, N, "eyes shut, feeling the whole river.", grow=[("thread", "ForeRay{k}1", 0.96, (1.0, 0.2, 0.5), 44.0), ("thread", "Paddle{k}", 0.6, (1.0, 0.0, -0.8), 42.0)]),
}


SPEC = {
    "species": "Platypus",
    "premise": "A wide flat bill, four webbed paddles and a tail like a plate. It hunts with its eyes shut and is never wrong about where you are.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ornithorhynchus anatinus (the platypus)", "kept": ["a wide flat bill", "webbed paddles", "a broad flat tail", "a spur"],
              "changed": ["two identical faces", "a sting beyond the tail"], "vessel": "no hull is a platypus"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 5.4, "feel": "Paddle, glide, paddle. The bill finds things before you do."},
}
