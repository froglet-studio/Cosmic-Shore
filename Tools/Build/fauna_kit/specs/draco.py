"""The Draco: a small lizard that opens its ribs and flies.

THE REAL ANIMAL (Draco volans, the flying dragon): a slim lizard whose ribs run out through two broad rounded sails, a pointed throat flag, thin limbs held
along the sail's leading edge, and a tail longer than all the rest.
THE HYPERSEA'S: N = 2, seen from above. The ribs show through the sail like the sticks of a fan.

PRISMS: 4 down the core + 2 on ribs of each sail (4) + 1 on each front limb (2) + 1 on each back limb (2) + 2 on the tail + 1 sting = 15.
MOTION (science): it does not flap: the sails flex and tilt, the tail steers.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, TAIL = 2, 58.0, 66.0
FLEX = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.6, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 1.4), design="core", step=3.6)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 0.33 * TAIL], [0, 0, -LONG - 0.66 * TAIL], [0, 0, -LONG - TAIL]], girth=(3.0, 0.2), design="spar", step=4.4, sway=FLEX)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.12, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(4.4, -6.0), P(5.8, -1.0), P(4.2, 5.0), P(2.2, 10.6), P(0.4, 12.0)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    side = K.grown(f"Side{k}", None, [P(1.2, -2.6), P(3.8, -9.0), P(5.6, -18.0), P(6.4, -34.0), P(4.6, -50.0), P(3.0, -LONG - 4.0), P(0.8, -LONG - 20.0)], girth=(0.9, 0.5), design="rib", section=2, step=4.0)
    flag = K.grown(f"Flag{k}", "Core", [Q(0.8, -4.0), Q(7.0, -5.0), Q(12.0, -9.0), Q(4.0, -12.0), Q(0.8, -14.0)], girth=(0.8, 0.5), design="rib", section=2, step=3.2)
    limbs += [face, side, flag]
    flex = lambda j: {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "phase": -0.3 * j}
    TIPS = ((38.0, -13.0), (45.0, -24.0), (44.0, -37.0), (36.0, -49.0), (23.0, -57.0))
    for j, (r, z) in enumerate(TIPS):                                                            # the ribs, bowed back
        z0 = -17.0 - 6.6 * j
        limbs.append(K.grown(f"Rib{k}_{j}", "Core", [P(0.8, z0), U(0.42 * r, 0.62 * z0 + 0.38 * z + 2.4), U(0.78 * r, 0.24 * z0 + 0.76 * z + 1.8), U(r, z)], girth=(1.2, 0.3), design="rib", section=2, step=4.2, sway=flex(j)))
        if j:
            membranes.append(K.web(f"Rib{k}_{j - 1}", f"Rib{k}_{j}", 3))
    prisms += K.plates(K.find(limbs, f"Rib{k}_1"), (0.56,), (0.6, 2.4, 6.0)) + K.plates(K.find(limbs, f"Rib{k}_3"), (0.58,), (0.6, 2.4, 6.0))
    fore = K.grown(f"Stride{k}_0", "Core", [P(0.8, -14.0), U(12.0, -10.0, 0.2), U(24.0, -4.0, 0.2), U(31.0, -3.0, 0.2)], girth=(1.9, 0.4), design="spar", section=2, step=3.6)
    hind = K.grown(f"Stride{k}_1", "Core", [P(0.8, -LONG + 4.0), U(12.0, -LONG - 5.0, 0.2), U(19.0, -LONG - 14.0, 0.2), U(26.0, -LONG - 25.0, 0.2)], girth=(2.0, 0.4), design="spar", section=2, step=3.6)
    limbs += [fore, hind]
    for s, limb in enumerate((fore, hind)):                                                      # three toes on each
        at = K.along(limb, 0.97)[0]
        r, z = math.hypot(at[0], at[1]), at[2]
        for q in (-1, 0, 1):
            limbs.append(K.grown(f"Toe{k}_{s}_{q + 1}", f"Stride{k}_{s}", [at, U(r + 6.0 - 1.2 * abs(q), z + 4.4 * q + (2.0 if s == 0 else -3.6), 0.2)], girth=(1.0, 0.1), design="spar", section=2, step=3.2))
        prisms += K.plates(limb, (0.52,), (0.6, 2.0, 4.6))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3)]
prisms += K.plates(core, (0.20, 0.42, 0.64, 0.86), (0.7, 4.0, 5.4)) + K.plates(pith, (0.22, 0.46), (0.6, 2.4, 6.0))
prisms.append(K.sting(pith, -LONG - TAIL + 0.4, 7.0))
TOES = [f"Toe{{k}}_{s}_{q}" for s in (0, 1) for q in (0, 1, 2)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the long glide.", grow=[("stream", "Rib{k}_2", 0.97, (0.8, 0.0, -0.8), 42.0)]),
    "Charge": K.form(limbs, N, "a sail full of sparks.", grow=[("blade", "Face{k}", 0.4, (1.0, 0.2, -0.2), 13.0)], thorns=["Stride{k}_1"], bare=["Side{k}", "Flag{k}"] + TOES),
    "Mass": K.form(limbs, N, "a kite that eats.", grow=[("prop", "Stride{k}_1", 0.4, (1.0, 0.0, 0.0), 9.0)], bare=TOES),
    "Space": K.form(limbs, N, "from the top of one world to the next.", grow=[("thread", "Rib{k}_0", 0.97, (1.0, 0.0, 0.2), 46.0)]),
}
SPEC = {
    "species": "Draco",
    "premise": "A small lizard that opens its ribs and flies. Closed, nobody looks twice. It counts on that.",
    "role": "predator", "symmetry": N, "lead": 13.0, "sway_hz": 0.4, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Draco volans (the flying dragon)", "kept": ["ribs that carry two rounded sails", "a throat flag", "thin limbs", "a tail longer than the body"],
              "changed": ["a flag on both faces"], "vessel": "no hull opens its ribs"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 6.0, "feel": "Open, lean, land. There is no flapping."},
}
