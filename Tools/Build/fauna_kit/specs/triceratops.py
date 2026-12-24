"""Triceratops: the shield bearer of the old country, three spears set in a scalloped frill as wide as its body.

THE REAL ANIMAL (Triceratops): seen from above, a parrot's beak, a short spear on the nose, two long ones over the brows, and behind them one huge round frill
with a row of points round its rim; then a barrel on four stout splayed limbs and a heavy tail.
THE HYPERSEA'S: N = 2, seen from above. The heart rides between the brow spears.

PRISMS: 3 round each half of the frill (6) + 2 on each flank (4) + 1 on each hind limb (2) + 1 sting = 13.
MOTION (science): the shield swings slowly from side to side and the tail answers it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 68.0
SWAY = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.4, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -58.0]], girth=(1.8, 0.9), design="core", step=4.0)
tail = K.grown("Tail", "Core", [[0, 0, -58.0], [0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 20.0]], girth=(0.9, 0.2), design="spar", step=3.4, sway=SWAY)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", "Core", [P(0.6, -12.0), P(8.0, -10.0), P(8.6, -4.0), P(5.4, 1.0), P(4.6, 7.0), P(2.4, 12.6), P(0.3, 16.0)], girth=(1.1, 0.5), design="rib", section=2, step=2.6)
    spear = K.grown(f"Spear{k}", f"Face{k}", [K.along(face, 0.42)[0], P(9.0, 4.0), P(10.8, 12.0), P(9.6, 20.6)], girth=(2.6, 0.12), design="spar", section=2, step=2.6)
    nose = K.grown(f"Prow{k}", f"Face{k}", [K.along(face, 0.76)[0], Q(4.0, 10.0), Q(6.4, 15.0)], girth=(1.3, 0.12), design="spar", section=2, step=2.0)
    limbs += [face, spear, nose]
    rim = [K.along(face, 0.36)[0]]
    for j in range(8):                                                                           # half the frill's rim: a round shield, a point on every scallop
        for dt, w in ((0.0, 1.0), (13.0, 1.13)):
            t = math.radians(4.0 + 21.5 * j + dt)
            u = min(t, math.pi) * 0.5                                                            # half a turn of rim over a quarter turn of angle
            rim.append(P(max(0.5, 25.0 * w * math.cos(u) ** 0.8), -9.0 - 20.0 * w * math.sin(u)))
    frill = K.grown(f"Frill{k}", f"Face{k}", rim, girth=(1.0, 0.7), design="rib", section=2, step=2.6)
    inner = K.grown(f"Boss{k}", f"Face{k}", [K.along(face, 0.30)[0], P(12.0, -14.0), P(9.4, -21.0), P(0.6, -24.6)], girth=(0.7, 0.5), design="rib", section=2, step=3.0)
    limbs += [frill, inner]
    membranes.append(K.web(frill, inner, 4))
    prisms += K.plates(frill, (0.36, 0.58, 0.78), (0.6, 2.2, 4.0))
    side = K.grown(f"Side{k}", "Core", [P(0.6, -29.0), P(9.0, -32.0), P(14.0, -42.0), P(12.0, -55.0), P(6.0, -66.0), P(2.6, -76.0), P(0.4, -LONG - 17.0)], girth=(1.1, 0.4), design="rib", section=2, step=3.4)
    ridge = K.grown(f"Ridge{k}", "Core", [Q(0.6, -16.0), Q(8.0, -28.0), Q(10.6, -44.0), Q(0.6, -57.0)], girth=(0.8, 0.5), design="rib", section=2, step=4.2)
    limbs += [side, ridge]
    prisms += K.plates(side, (0.24, 0.44), (0.6, 2.2, 5.0))
    for s, z in enumerate((-37.0, -52.0)):
        out = K.grown(f"Pillar{k}_{s}", "Core", [P(0.6, z), P(13.0, z + 1.0), P(18.4, z + (4.0 if s == 0 else -1.0)), P(21.0, z + (7.4 if s == 0 else 2.6))], girth=(1.0, 0.5), design="rib", section=2, step=3.2)
        rear = K.grown(f"Post{k}_{s}", "Core", [P(0.6, z - 5.0), P(12.0, z - 6.0), P(20.0, z - (2.6 if s == 0 else 7.6)), P(23.4, z + (3.0 if s == 0 else -1.6))], girth=(1.0, 0.5), design="rib", section=2, step=3.2)
        limbs += [out, rear]
        membranes.append(K.web(out, rear, 3))
        if s:
            prisms += K.plates(out, (0.70,), (0.5, 1.8, 3.6))
membranes += [K.web("Face0", "Face1", 4), K.web("Side0", "Side1", 4), K.web("Boss0", "Boss1", 3)]
prisms.append(K.sting(tail, -LONG - 19.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the first three steps of a charge.", grow=[("stream", "Frill{k}", 0.4, (0.7, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "every point on the shield is awake.", grow=[("blade", "Pillar{k}_0", 0.9, (1.0, 0.0, 0.5), 8.0)], thorns=["Frill{k}"], bare=["Boss{k}", "Side{k}", "Ridge{k}", "Post{k}_0", "Post{k}_1"]),
    "Mass": K.form(limbs, N, "a gate, shut.", grow=[("prop", "Pillar{k}_0", 0.9, (1.0, 0.0, 0.4), 8.0)]),
    "Space": K.form(limbs, N, "the last one on the plain.", grow=[("thread", "Spear{k}", 0.95, (0.5, 0.0, 1.0), 6.0), ("thread", "Frill{k}", 0.4, (1.0, 0.0, -0.4), 26.0)]),
}
SPEC = {
    "species": "Triceratops",
    "premise": "The shield bearer of the old country: three spears set in a scalloped frill as wide as its body, and a barrel that never gives ground. It is for standing behind, or for turning to face.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 21.0,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Triceratops horridus", "kept": ["two brow horns and a nose horn", "the scalloped frill", "the beak", "four stout splayed limbs", "the heavy tail"],
              "changed": ["the nose spear stands on both faces: no up", "the tail ends in a sting"], "vessel": "no hull is a triceratops"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 3.0,
                   "feel": "It turns to face you and then it comes: slow round, heavy forward."},
}
