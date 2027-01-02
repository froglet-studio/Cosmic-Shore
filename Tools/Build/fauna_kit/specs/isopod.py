"""The Isopod: a row of plates that walks. Touch it and it is a ball.

THE REAL ANIMAL (Isopoda, the pill bugs and the giants of the deep floor): an oval of overlapping arched plates, a small shield of a head with
two bent feelers, seven pairs of short limbs that barely show, and a fan of a tail.
THE HYPERSEA'S: N = 2, seen from above. Each plate is a hoop from side to side with a point at each end.

PRISMS: 1 on each of 7 plates + 1 on each point of 3 of them (6) + 1 on each blade of the tail (2) + 1 sting = 16.
MOTION (science): a ripple of small steps runs from front to back; the plates slide over each other as it turns.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, PLATES = 2, 70.0, 7
FLEX = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.5, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.8, 0.8), design="core", step=3.4, sway=FLEX)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0]], girth=(0.6, 0.15), design="spar", step=4.0, sway=FLEX)


def wide(t):
    """Half the width of the plate a share t of the way back."""
    return 23.0 * math.sin(math.pi * (0.24 + 0.58 * t)) ** 0.75


limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.2, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(9.0, -8.0), P(13.4, -5.0), P(11.0, 1.4), P(5.6, 4.6), P(0.4, 5.6)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.76)[0], P(11.0, 9.6), P(20.0, 12.0), P(29.0, 6.0), P(36.0, 3.0)], girth=(1.1, 0.2), design="spar", section=2, step=3.2, sway={"dir": "radial", "amp": 1.4, "waves": 0.4})
    limbs += [face, feeler]
    for j in range(PLATES):                                                                      # a plate: a leading edge and a hem that meet in a swept-back point
        t = j / (PLATES - 1)
        z, d, r = -8.6 - 7.6 * j, 8.8, wide(t)
        tip = P(r + 2.2, z - 1.45 * d)
        limbs.append(K.grown(f"Plate{k}_{j}", "Core", [P(0.7, z), P(0.55 * r, z - 0.3), P(0.93 * r, z - 2.4), P(r + 1.6, z - 0.72 * d), tip], girth=(1.1, 0.6), design="rib", section=2, step=3.6, sway=FLEX))
        limbs.append(K.grown(f"Hem{k}_{j}", "Core", [P(0.7, max(z - d, -LONG + 0.6)), P(0.55 * r, z - 1.02 * d), P(0.86 * r, z - 1.12 * d), tip], girth=(0.6, 0.4), design="rib", section=2, step=4.6, sway=FLEX))
        membranes.append(K.web(f"Plate{k}_{j}", f"Hem{k}_{j}", 2))
        if j in (1, 3, 5):
            prisms += K.plates(K.find(limbs, f"Plate{k}_{j}"), (0.80,), (0.6, 2.2, 4.4))
            limbs.append(K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z - 2.0), U(r + 1.0, z - 4.0, 0.3), U(r + 9.0, z - 7.0 - 1.4 * j, 0.36), U(r + 12.0, z - 13.0 - 1.6 * j, 0.36)], girth=(1.0, 0.3), design="spar", section=2, step=4.4,
                                 sway={"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "phase": -0.9 * j}))
    dome = K.grown(f"Dome{k}", "Core", [Q(0.8, -5.0), Q(9.0, -16.0), Q(12.4, -34.0), Q(9.0, -52.0), Q(0.8, -LONG + 0.5)], girth=(0.8, 0.5), design="rib", section=2, step=4.0, sway=FLEX)
    limbs.append(dome)
    out = K.grown(f"Oar{k}", "Core", [P(0.8, -LONG + 4.0), P(10.0, -LONG - 1.0), P(16.0, -LONG - 8.0), P(12.6, -LONG - 17.0)], girth=(1.0, 0.5), design="rib", section=2, step=3.6, sway=FLEX)
    inner = K.grown(f"Tab{k}", "Core", [P(0.6, -LONG + 0.6), P(5.4, -LONG - 5.0), P(7.4, -LONG - 12.0), P(5.0, -LONG - 20.0)], girth=(0.7, 0.4), design="rib", section=2, step=4.4, sway=FLEX)
    limbs += [out, inner]
    membranes.append(K.web(out, inner, 3))
    prisms += K.plates(out, (0.66,), (0.6, 2.4, 5.0))
membranes += [K.web("Face0", "Face1", 3), K.web("Tab0", "Tab1", 3)]
prisms += K.plates(core, tuple(0.17 + 0.112 * j for j in range(PLATES)), (0.7, 6.0, 5.2))
prisms.append(K.sting(pith, -LONG - 27.6, 6.0))
HEMS = [f"Hem{{k}}_{j}" for j in range(PLATES)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "unrolling: a ribbon off each oar.", grow=[("stream", "Oar{k}", 0.96, (0.8, 0.0, -0.8), 38.0)]),
    "Charge": K.form(limbs, N, "every plate raised.", grow=[("blade", "Oar{k}", 0.3, (1.0, 0.2, 0.2), 20.0)], thorns=["Plate{k}_2"], bare=["Dome{k}", "Tab{k}", "Stride{k}_1", "Stride{k}_3", "Stride{k}_5"] + HEMS),
    "Mass": K.form(limbs, N, "the giant of the floor.", grow=[("prop", "Oar{k}", 0.4, (1.0, 0.0, 0.2), 10.0)]),
    "Space": K.form(limbs, N, "feelers for the dark.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.3), 44.0)]),
}
SPEC = {
    "species": "Isopod",
    "premise": "A row of plates that walks. Touch it and it is a ball. Leave it alone and it is a row of plates that walks.",
    "role": "omnivore", "symmetry": N, "lead": 12.0, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Isopoda (the pill bugs and the giant isopods)", "kept": ["seven overlapping plates", "two bent feelers", "many short limbs", "a fan of a tail"],
              "changed": ["plated on both faces"], "vessel": "no hull is hooped"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "feel": "Trundle. Nothing here is urgent."},
}
