"""The Feather Star: ten plumes on a knot, rowing by turns.

THE REAL ANIMAL (Comatulida, the crinoids that let go of the stalk): a small cup, ten long arms fringed on both sides like feathers, a ring of
short hooks beneath, and a swim in which half the arms beat down while the other half rise.
THE HYPERSEA'S: N = 5, two plumes to a side, one set high and one low. It swims cup first, plumes trailing and curling.

PRISMS: 1 on each plume (10) + 1 at the root of each upper plume (5) + 1 sting = 16.
MOTION (science): the two sets of plumes beat by turns, half a stroke apart.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
STEP = math.pi / N
pith = K.grown("Pith", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -62.0]], girth=(3.4, 0.2), design="core", step=5.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, da=0.0, a=a: K.polar(r, a + da, z)
    for s, (da, pts) in enumerate(((0.0, ((1.6, -2.4), (12.0, -8.0), (25.0, -10.0), (37.0, -18.0), (44.0, -31.0), (43.0, -44.0), (37.0, -49.0))),
                                   (STEP, ((1.6, -2.4), (8.0, -12.0), (17.0, -22.0), (26.0, -37.0), (29.0, -53.0), (25.0, -66.0), (19.0, -69.0))))):
        beat = {"dir": "radial", "amp": 4.6, "waves": 0.35, "phase": math.pi * s}
        plume = K.grown(f"Plume{k}_{s}", None, [P(r, z, da) for r, z in pts], girth=(1.6, 0.4), design="core", section=2, step=4.0, sway=beat)
        limbs.append(plume)
        for e in (-1, 1):                                                                        # the fringe: one line a side with a vane between, broad in the middle of the plume
            line, m = [K.along(plume, 0.14)[0]], 5
            for i in range(m):
                at, _ = K.along(plume, 0.17 + 0.78 * (i + 0.5) / m)
                r, z = math.hypot(at[0], at[1]), at[2]
                w = 4.8 * math.sin(math.pi * (0.14 + 0.88 * (i + 0.5) / m)) ** 0.7
                line.append(P(r, z - 2.0, da + e * math.atan2(w, r)))
            limbs.append(K.grown(f"Fringe{k}_{s}_{e}", f"Plume{k}_{s}", line, girth=(0.5, 0.25), design="spar", section=2, step=7.0, sway=beat))
        membranes.append(K.web(f"Fringe{k}_{s}_-1", f"Fringe{k}_{s}_1", 2))                         # one vane, the plume down its middle
        prisms += K.plates(plume, (0.46,), (0.7, 2.6, 5.6))
        if s == 0:
            prisms += K.plates(plume, (0.17,), (0.7, 2.8, 4.6))
prisms.append(K.sting(pith, -61.6, 8.0))
FRINGE = [f"Fringe{{k}}_{s}_{e}" for s in (0, 1) for e in (-1, 1)]
FORMS = {
    "Time": K.form(limbs, N, "the down stroke: a ribbon off each plume.", grow=[("stream", "Fringe{k}_1_1", 0.4, (0.5, 0.0, -1.0), 44.0)]),
    "Charge": K.form(limbs, N, "ten plumes, all awake.", grow=[("blade", "Fringe{k}_1_1", 0.4, (0.8, 0.0, -0.4), 14.0)], thorns=["Plume{k}_0"], bare=FRINGE),
    "Mass": K.form(limbs, N, "the old one, too broad to hurry.", grow=[("prop", "Fringe{k}_1_1", 0.4, (0.5, 0.0, -1.0), 5.0)], bare=FRINGE),
    "Space": K.form(limbs, N, "a star that comes to you.", grow=[("thread", "Fringe{k}_1_1", 0.4, (0.6, 0.0, -1.0), 46.0)]),
}
SPEC = {
    "species": "FeatherStar",
    "premise": "Ten plumes on a knot, rowing by turns. It let go of its stalk a very long time ago and has not looked back.",
    "role": "omnivore", "symmetry": N, "lead": 3.0, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Comatulida (the feather stars)", "kept": ["ten arms fringed like feathers", "two sets of arms beating by turns"],
              "changed": ["it swims cup first"], "vessel": "no hull is plumed"},
    "spindles": [pith] + limbs, "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 17.0, "mouth_reach": 34.0, "attack": "lunge", "turn_rate": 5.0, "feel": "Row, glide, row. Never hurry a feather."},
}
