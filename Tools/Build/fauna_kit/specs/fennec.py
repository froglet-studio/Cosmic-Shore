"""The Fennec: two enormous ears, a small sharp face between them, and a brush that arrives a moment later.

THE REAL ANIMAL (Vulpes zerda): the smallest fox, with ears nearly as long as its body, a short pointed face, thin quick limbs, and a thick brush
of a tail with a dark tip.
THE HYPERSEA'S: N = 2, seen from above. The ears are dishes on either side of the crystal, and they turn before it does.

PRISMS: 2 on each ear (4) + 4 down the core + 1 on each limb (4) + 1 on each edge of the brush (2) + 1 sting = 15.
MOTION (science): a bounding gait: front limbs together, then hind; the brush follows in a slow wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
TAIL = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.6, "pow": 1.2}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.8, 1.0), design="core", step=3.2)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 50.0]], girth=(1.0, 0.2), design="spar", step=4.4, sway=TAIL)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.18, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(6.4, -9.0), P(8.6, -4.0), P(5.6, 2.0), P(2.6, 7.0), P(0.3, 13.0)], girth=(0.9, 0.6), design="rib", section=2, step=2.6)
    front = K.grown(f"Dish{k}", f"Face{k}", [K.along(face, 0.52)[0], P(17.0, 1.0), P(27.0, -3.0), P(35.0, -11.5)], girth=(1.2, 0.5), design="rib", section=2, step=3.2, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2})
    rear = K.grown(f"Hem{k}", f"Face{k}", [K.along(face, 0.24)[0], P(11.0, -17.0), P(21.0, -20.0), P(35.0, -11.5)], girth=(1.0, 0.5), design="rib", section=2, step=3.2, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2})
    limbs += [face, front, rear]
    membranes.append(K.web(front, rear, 4))
    prisms += K.plates(rear, (0.42, 0.74), (0.7, 2.6, 5.0))
    side = K.grown(f"Side{k}", None, [P(1.2, -2.6), P(3.4, -11.0), P(7.6, -18.0), P(6.0, -30.0), P(7.4, -40.0), P(2.2, -LONG)], girth=(0.8, 0.5), design="rib", section=2, step=3.4)
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.6), Q(4.0, -12.0), Q(6.4, -22.0), Q(6.0, -38.0), Q(1.6, -LONG)], girth=(0.6, 0.3), design="rib", section=2, step=4.2)
    limbs += [side, keel]
    for j, (s, pts) in enumerate(((0.42, ((14.0, -25.0), (19.0, -29.0), (18.0, -37.0), (20.0, -41.0))), (0.80, ((15.0, -42.0), (20.0, -51.0), (18.0, -62.0), (20.0, -67.0))))):
        stride = K.grown(f"Stride{k}_{j}", f"Side{k}", [K.along(side, s)[0]] + [U(*q) for q in pts], girth=(1.8, 0.6), design="spar", section=2, step=3.2, sway={"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "phase": 2.6 * j})
        limbs.append(stride)
        prisms += K.plates(stride, (0.42 if j else 0.36,), (0.6, 2.0, 4.4))
    brush = K.grown(f"Brush{k}", "Core", [P(0.8, -LONG + 0.4), P(4.0, -LONG - 7.0), P(9.4, -LONG - 20.0), P(8.6, -LONG - 34.0), P(1.6, -LONG - 47.0)], girth=(0.9, 0.4), design="rib", section=2, step=3.6, sway=TAIL)
    limbs.append(brush)
    prisms += K.plates(brush, (0.55,), (0.6, 2.4, 5.4))
    for j in range(4):                                                                           # the fur of the brush: short strokes off its edge
        at, _ = K.along(brush, 0.30 + 0.16 * j)
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Tuft{k}_{j}", f"Brush{k}", [at, P(r + 2.4, z - 3.4), P(r + 2.8, z - 8.0)], girth=(0.5, 0.1), design="spar", section=2, step=3.0, sway=TAIL))
membranes += [K.web("Side0", "Keel0", 3), K.web("Keel0", "Side1", 3), K.web("Side1", "Keel1", 3), K.web("Keel1", "Side0", 3), K.web("Face0", "Face1", 3), K.web("Brush0", "Brush1", 4)]
prisms += K.plates(core, (0.26, 0.46, 0.66, 0.86), (0.7, 3.4, 5.0))
prisms.append(K.sting(pith, -LONG - 49.6, 6.0))
TUFTS = [f"Tuft{{k}}_{j}" for j in range(4)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (2.2, 1.4), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "mid-bound: a ribbon off each ear.", grow=[("stream", "Dish{k}", 0.96, (0.8, 0.0, -0.8), 40.0)]),
    "Charge": K.form(limbs, N, "every hair up.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.2, -0.3), 22.0)], thorns=["Brush{k}"], bare=["Keel{k}"] + TUFTS),
    "Mass": K.form(limbs, N, "the winter coat.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, 0.0), 11.0)]),
    "Space": K.form(limbs, N, "it can hear the next cell.", grow=[("thread", "Dish{k}", 0.96, (1.0, 0.0, 0.2), 44.0), ("thread", "Brush{k}", 0.6, (0.8, 0.0, -1.0), 42.0)]),
}
SPEC = {
    "species": "Fennec",
    "premise": "Two enormous ears, a small sharp face between them, and a brush that arrives a moment later. It heard you an hour ago.",
    "role": "omnivore", "symmetry": N, "lead": 14.0, "sway_hz": 0.9, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Vulpes zerda (the fennec fox)", "kept": ["ears nearly as long as the body", "a short pointed face", "the thick brush"],
              "changed": ["the ears lie flat to either side"], "vessel": "no hull has dishes at its nose"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "feel": "Listen, then spring."},
}
