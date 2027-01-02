"""The Moloch: a small slow lizard that is thorns all the way.

THE REAL ANIMAL (Moloch horridus, the thorny devil): a small head with two great horns over the brow, a false head on the neck, a flat body and a
blunt upturned tail set with rows of broad thorns, and a rocking walk.
THE HYPERSEA'S: N = 2, seen from above. Every edge of it ends in a thorn, and each thorn is broad at the root.

PRISMS: 7 down the core + 1 on each limb (4) + 3 on the thorns of each flank (6) + 1 sting = 18.
MOTION (science): it rocks forward and back before each step, like a leaf in the wind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
ROCK = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.1}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 1.2), design="core", step=3.4)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 44.0]], girth=(1.2, 0.2), design="spar", step=4.4)
limbs, membranes, prisms = [], [], []
OUT = [(1.2, -2.6), (6.0, -10.0), (6.4, -15.0), (11.4, -21.0), (15.0, -32.0), (13.6, -44.0), (7.6, -53.0), (6.2, -64.0), (4.6, -80.0), (1.2, -LONG - 34.0)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.18, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(6.6, -7.4), P(7.6, -2.6), P(5.2, 3.6), P(0.4, 8.6)], girth=(1.0, 0.7), design="rib", section=2, step=2.6)
    horn = K.grown(f"Horn{k}", f"Face{k}", [K.along(face, 0.50)[0], P(11.6, 0.6), P(14.6, 8.4)], girth=(4.6, 0.1), design="spar", section=2, step=2.8)
    side = K.grown(f"Side{k}", None, [P(*q) for q in OUT], girth=(1.0, 0.5), design="rib", section=2, step=3.6)
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.6), Q(4.6, -12.0), Q(8.0, -28.0), Q(7.0, -44.0), Q(1.4, -LONG)], girth=(0.7, 0.4), design="rib", section=2, step=4.4)
    limbs += [face, horn, side, keel]
    for j in range(9):                                                                           # the thorns of the flank and the tail
        t = 0.21 + 0.080 * j
        at = K.along(side, t)[0]
        r, z = math.hypot(at[0], at[1]), at[2]
        long = (6.4, 7.6, 8.6, 9.2, 8.6, 7.6, 6.8, 6.0, 5.0)[j]
        h = 0.10 if j % 2 else -0.06
        limbs.append(K.grown(f"Thorn{k}_{j}", f"Side{k}", [at, U(r + 0.52 * long, z - 0.16 * long, h), U(r + long, z - 0.62 * long, h)], girth=(4.4 - 0.22 * j, 0.1), design="spar", section=2, step=3.0))
        if j in (0, 2, 4):
            prisms += K.plates(limbs[-1], (0.34,), (0.6, 2.0, 3.6))
    for j in range(3):                                                                           # and a file of them down each face
        z = -16.0 - 13.0 * j
        at, _ = K.along(keel, 0.30 + 0.21 * j)
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Spike{k}_{j}", f"Keel{k}", [at, Q(r + 4.0, z - 1.6), Q(r + 7.4, z - 5.4)], girth=(3.0, 0.1), design="spar", section=2, step=3.0))
    for j, (z0, pts) in enumerate(((-19.0, ((22.0, -15.0), (30.0, -10.0), (31.0, -2.0), (36.0, 2.0))), (-46.0, ((21.0, -51.0), (28.0, -59.0), (26.0, -68.0), (31.0, -73.0))))):
        stride = K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z0)] + [U(*q) for q in pts], girth=(2.4, 0.7), design="spar", section=2, step=3.2, sway=dict(ROCK, phase=2.8 * j))
        limbs.append(stride)
        prisms += K.plates(stride, (0.50 if j else 0.46,), (0.6, 2.2, 4.2))
        at = K.along(stride, 0.62)[0]
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Spur{k}_{j}", f"Stride{k}_{j}", [at, U(r + 3.6, z - 1.6), U(r + 7.4, z - 4.4)], girth=(2.8, 0.1), design="spar", section=2, step=3.0, sway=dict(ROCK, phase=2.8 * j)))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 4)]
prisms += K.plates(core, tuple(0.17 + 0.13 * j for j in range(7)), (0.7, 4.2, 5.2))
prisms.append(K.sting(pith, -LONG - 43.6, 6.0))
SMALL = [f"Spike{{k}}_{j}" for j in range(3)] + ["Spur{k}_0", "Spur{k}_1"]

K.stout_all(["Stride#_#", "Horn#", "Spike#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "as fast as it goes: ribbons off its heels.", grow=[("stream", "Stride{k}_1", 0.97, (0.8, 0.0, -0.8), 38.0)]),
    "Charge": K.form(limbs, N, "what the thorns were for.", grow=[("blade", "Face{k}", 0.3, (1.0, 0.2, -0.3), 13.0)], thorns=["Horn{k}"], bare=["Keel{k}"] + SMALL),
    "Mass": K.form(limbs, N, "a rock that decided to go.", grow=[("prop", "Stride{k}_1", 0.4, (1.0, 0.0, 0.0), 9.0)], bare=SMALL),
    "Space": K.form(limbs, N, "a very long walk.", grow=[("thread", "Horn{k}", 0.97, (0.5, 0.0, 1.0), 42.0)]),
}
SPEC = {
    "species": "Moloch",
    "premise": "A small slow lizard that is thorns all the way. It has never once needed to hurry.",
    "role": "predator", "symmetry": N, "lead": 14.0, "sway_hz": 0.4, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Moloch horridus (the thorny devil)", "kept": ["two great horns over the brow", "rows of broad thorns on flank, limb and tail", "a flat body", "the rocking walk"],
              "changed": ["thorned on both faces"], "vessel": "no hull is thorned all round"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "feel": "Rock, rock, step. Let them come to you."},
}
