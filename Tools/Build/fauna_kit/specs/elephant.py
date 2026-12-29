"""Elephant: the patient giant of the dry country, two great veined sails, two long curves of ivory and a hose that finds the way.

THE REAL ANIMAL (Loxodonta): seen from above, a broad brow with ears as wide as the body is long, thrown open; tusks curving out and in again on either side
of a ringed trunk; a barrel of a body on four pillars; a thin tail with a brush.
THE HYPERSEA'S: N = 2, seen from above. The heart rides in the brow.

PRISMS: 2 on the front of each sail (4) + 2 on each flank (4) + 1 on each pillar behind (2) + 1 sting = 11.
MOTION (science): the sails fan slowly, one after the other; the hose sways from side to side; the body hardly moves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 72.0
FAN = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.4}
CURL = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.5, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=4.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.7, 0.2), design="spar", step=3.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    brow = K.grown(f"Brow{k}", "Core", [P(0.6, -15.0), P(6.4, -13.0), P(8.4, -7.0), P(7.6, -1.0), P(5.0, 3.4), P(3.0, 5.6)], girth=(1.1, 0.7), design="rib", section=2, step=2.6)
    rings = [K.along(brow, 1.0)[0]]
    for j in range(5):                                                                           # the hose, ring behind ring
        rings += [P(3.4 - 0.36 * j, 6.6 + 3.0 * j), P(2.3 - 0.28 * j, 8.4 + 3.0 * j)]
    hose = K.grown(f"Hose{k}", f"Brow{k}", rings + [P(0.4, 21.0)], girth=(0.6, 0.3), design="rib", section=2, step=2.0, sway=CURL)
    tusk = K.grown(f"Ivory{k}", f"Brow{k}", [K.along(brow, 0.82)[0], P(8.6, 7.0), P(10.6, 12.6), P(8.6, 18.6)], girth=(2.2, 0.2), design="spar", section=2, step=2.4)
    limbs += [brow, hose, tusk]
    rays = ((21.0, 0.0), (31.0, -4.6), (35.0, -13.0), (32.0, -22.4), (24.0, -29.4), (14.6, -29.6))
    for j, (r, z) in enumerate(rays):                                                            # a sail: veins from the brow to one round hem
        root = K.along(brow, 0.62 - 0.09 * j)[0]
        limbs.append(K.grown(f"Vein{k}_{j}", f"Brow{k}", [root, U(8.0 + 0.45 * (r - 8.0), root[2] + 0.36 * (z - root[2]) + (1.6 if j < 2 else 0.0)), U(r, z)], girth=(1.0 if j == 0 else 0.5, 0.35), design="rib", section=2, step=4.0, sway=FAN))
        if j:
            membranes.append(K.web(f"Vein{k}_{j - 1}", f"Vein{k}_{j}", 3))
    hem = K.grown(f"Hem{k}", f"Vein{k}_0", [K.along(K.find(limbs, f"Vein{k}_{j}"), 1.0)[0] for j in range(6)], girth=(0.8, 0.6), design="rib", section=2, step=2.4, sway=FAN)
    limbs.append(hem)                                                                            # one round rim, so the sail reads as an ear and not as a bat's hand
    prisms += K.plates(K.find(limbs, f"Vein{k}_1"), (0.52, 0.86), (0.5, 2.0, 4.4))
    side = K.grown(f"Side{k}", "Core", [P(0.6, -14.0), P(8.0, -19.0), P(13.4, -31.0), P(15.6, -46.0), P(14.0, -61.0), P(7.0, -70.6), P(0.6, -LONG)], girth=(1.1, 0.6), design="rib", section=2, step=3.4)
    ridge = K.grown(f"Ridge{k}", "Core", [Q(0.6, -10.0), Q(8.0, -20.0), Q(11.0, -38.0), Q(10.0, -57.0), Q(0.6, -LONG)], girth=(0.8, 0.5), design="rib", section=2, step=4.2)
    limbs += [side, ridge]
    prisms += K.plates(side, (0.40, 0.58), (0.6, 2.2, 5.0))
    for s, z in enumerate((-33.0, -59.0)):                                                       # the pillars, seen past the barrel
        out = K.grown(f"Pillar{k}_{s}", "Core", [P(0.6, z), P(13.0, z + 3.0), P(19.4, z + 5.4), P(20.6, z + 2.4)], girth=(1.0, 0.7), design="rib", section=2, step=3.2)
        rear = K.grown(f"Post{k}_{s}", "Core", [P(0.6, z - 5.0), P(13.0, z - 3.4), P(19.4, z - 3.0), P(20.6, z + 1.6)], girth=(1.0, 0.7), design="rib", section=2, step=3.2)
        limbs += [out, rear]
        membranes.append(K.web(out, rear, 3))
        if s:
            prisms += K.plates(out, (0.78,), (0.5, 1.8, 3.6))
membranes += [K.web("Brow0", "Brow1", 4), K.web("Hose0", "Hose1", 2), K.web("Side0", "Side1", 5)]
prisms.append(K.sting(tail, -LONG - 12.6, 6.0))
VEINS = [f"Vein{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "it remembers the way to the water.", grow=[("stream", "Vein{k}_2", 0.97, (0.7, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "ears wide, and no further warning.", grow=[("blade", "Pillar{k}_0", 0.9, (1.0, 0.0, 0.3), 8.0)], thorns=["Vein{k}_1"], bare=["Hem{k}", "Side{k}", "Ridge{k}", "Post{k}_0", "Post{k}_1", "Vein{k}_0"] + VEINS[2:]),
    "Mass": K.form(limbs, N, "the wall the others walk behind.", grow=[("prop", "Pillar{k}_0", 0.9, (1.0, 0.0, 0.2), 8.0)]),
    "Space": K.form(limbs, N, "a low call, heard a day away.", grow=[("thread", "Vein{k}_2", 0.97, (1.0, 0.0, 0.0), 30.0)]),
}
SPEC = {
    "species": "Elephant",
    "premise": "A vast gentle walker of the dry cells: two veined sails fan either side of a broad brow, ivory curves ahead, and a ringed hose sways before it. It is for calm in the company of something enormous.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 21.2,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Loxodonta africana (African elephant)", "kept": ["ears wide as the body is long", "tusks curving out and in", "a ringed trunk", "four pillars", "the brushed tail"],
              "changed": ["both faces are the same: no up", "the tail ends in a sting"], "vessel": "no hull is an elephant"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 2.4,
                   "feel": "Slow to start and very hard to stop: fan the sails, lean, and let the weight do it."},
}
