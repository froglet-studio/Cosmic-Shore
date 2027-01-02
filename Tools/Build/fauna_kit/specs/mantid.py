"""The Mantid (the praying mantis; "Mantis" is the reef's mantis shrimp): a three-cornered face, a neck like a stalk and two folded blades. All the rest of it is patience.

THE REAL ANIMAL (Mantodea): a triangle of a head with an eye at each corner, a prothorax as long and thin as a stalk, fore limbs folded like
pocket knives with a row of spines on both edges, four thin walking limbs, and a leaf of folded wings over a long body.
THE HYPERSEA'S: N = 2, seen from above. The crystal is held between the eyes; the knives open on either side of it.

PRISMS: 1 in each eye (2) + 2 on each knife (4) + 5 down the core + 2 on each wing case (4) + 1 sting = 16.
MOTION (science): it sways like a leaf in a small wind, then the knives go.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
LEAF = {"dir": [1, 0, 0], "amp": 2.2, "waves": 0.25, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.2, 0.42, 0.7, 1.0)], girth=(2.0, 0.8), design="core", step=3.4, sway=LEAF)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 15.0]], girth=(0.6, 0.15), design="spar", step=4.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.2, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.6), P(3.4, -8.0), P(6.6, -8.8), P(10.6, -7.0), P(8.0, -1.0), P(4.0, 4.0), P(0.4, 7.4)], girth=(0.9, 0.7), design="rib", section=2, step=2.4)
    lens = K.grown(f"Lens{k}", f"Face{k}", [K.along(face, 0.36)[0], P(9.6, -10.6), P(13.6, -8.8), P(13.8, -4.6), P(9.8, -2.6)], girth=(1.3, 0.8), design="rib", section=2, step=2.4)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.80)[0], P(6.0, 11.0), P(11.0, 18.0), P(19.0, 23.0)], girth=(0.5, 0.1), design="whip", section=2, step=3.6, sway={"dir": "radial", "amp": 1.2, "waves": 0.5})
    limbs += [face, lens, feeler]
    membranes.append(K.web(face, lens, 3))
    prisms += K.plates(lens, (0.50,), (0.7, 2.2, 3.4))
    stalk = K.grown(f"Stalk{k}", "Core", [P(0.8, -8.0), P(2.6, -12.0), P(4.4, -18.0), P(2.6, -27.0), P(2.4, -40.0), P(4.6, -44.0)], girth=(0.8, 0.6), design="rib", section=2, step=3.6)
    limbs.append(stalk)
    knife = K.grown(f"Knife{k}", f"Stalk{k}", [K.along(stalk, 0.28)[0], U(12.0, -25.0), U(20.0, -27.0), U(27.0, -18.0), U(31.0, -4.0), U(33.0, 9.0)], girth=(3.4, 1.8), design="spar", section=2, step=2.8,
                    sway={"dir": [0, 0, 1], "amp": 1.2, "waves": 0.2})
    fold = K.grown(f"Fold{k}", f"Knife{k}", [K.along(knife, 0.99)[0], U(29.0, 12.0), U(25.2, 4.0), U(22.6, -7.0), U(17.0, -14.0)], girth=(2.4, 0.3), design="spar", section=2, step=2.8, sway={"dir": [0, 0, 1], "amp": 2.6, "waves": 0.3})
    limbs += [knife, fold]
    prisms += K.plates(knife, (0.30, 0.66), (0.7, 2.4, 5.2))
    for j in range(5):                                                                           # the spines: each stands across the gap toward the other blade
        at, _ = K.along(knife, 0.52 + 0.095 * j)
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Spine{k}_{j}", f"Knife{k}", [at, U(r - 2.6, z + 0.9), U(r - 5.0, z + 2.8)], girth=(0.7, 0.1), design="spar", section=2, step=2.6))
    for j, (z0, pts) in enumerate((                                                              # the walking limbs, thin and high at the knee
            (-42.0, ((20.0, -34.0), (37.0, -26.0), (44.0, -34.0), (54.0, -42.0))),
            (-46.0, ((18.0, -52.0), (34.0, -62.0), (41.0, -80.0), (50.0, -97.0))))):
        limbs.append(K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z0)] + [U(r, z, 0.24) for r, z in pts], girth=(1.1, 0.3), design="spar", section=2, step=4.4,
                             sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.3, "phase": 1.6 * j}))
    case = K.grown(f"Case{k}", "Core", [P(0.8, -44.0), P(7.6, -48.0), P(11.4, -60.0), P(11.6, -76.0), P(8.4, -94.0), P(3.0, -108.0)], girth=(1.0, 0.4), design="rib", section=2, step=3.8, sway=LEAF)
    seam = K.grown(f"Seam{k}", "Core", [P(0.6, -46.0), P(2.2, -58.0), P(2.6, -76.0), P(1.8, -LONG + 1.0)], girth=(0.5, 0.3), design="rib", section=2, step=5.0, sway=LEAF)
    keel = K.grown(f"Keel{k}", "Core", [Q(0.8, -44.0), Q(5.0, -54.0), Q(6.0, -70.0), Q(3.4, -88.0), Q(0.8, -LONG + 0.5)], girth=(0.6, 0.3), design="rib", section=2, step=4.4, sway=LEAF)
    limbs += [case, seam, keel]
    membranes.append(K.web(case, seam, 4))
    prisms += K.plates(case, (0.42, 0.66), (0.6, 2.2, 5.2))
membranes += [K.web("Face0", "Face1", 3), K.web("Stalk0", "Stalk1", 3)]
prisms += K.plates(core, (0.16, 0.30, 0.54, 0.70, 0.86), (0.7, 3.4, 5.4))
prisms.append(K.sting(pith, -LONG - 14.6, 6.0))
SPINES = [f"Spine{{k}}_{j}" for j in range(5)]
K.stout_all(["Stride#_#", "Knife#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game

K.stout_all(["Fold#", "Feeler#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "already struck: ribbons where the wings were.", grow=[("stream", "Case{k}", 0.96, (0.7, 0.0, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "all edge.", grow=[("blade", "Case{k}", 0.3, (1.0, 0.2, -0.4), 24.0)], thorns=["Stride{k}_1"], bare=["Feeler{k}", "Seam{k}", "Keel{k}", "Stride{k}_0"] + SPINES),
    "Mass": K.form(limbs, N, "the old queen: heavy in the case, sure on her limbs.", grow=[("prop", "Case{k}", 0.5, (1.0, 0.0, 0.0), 12.0)]),
    "Space": K.form(limbs, N, "a twig that goes on.", grow=[("thread", "Stride{k}_0", 0.96, (1.0, 0.0, 0.3), 42.0), ("thread", "Stride{k}_1", 0.96, (0.6, 0.0, -1.0), 42.0)]),
}
SPEC = {
    "species": "Mantid",
    "premise": "A three-cornered face, a neck like a stalk and two folded blades. All the rest of it is patience.",
    "role": "predator", "symmetry": N, "lead": 26.0, "sway_hz": 0.45, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Mantodea (the praying mantises)", "kept": ["the three-cornered head with an eye at each corner", "the long thin prothorax", "spined folding fore limbs", "wings folded into a leaf"],
              "changed": ["the crystal is held between the eyes"], "vessel": "no hull carries folded blades"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 5.0, "feel": "Hold still. Hold still. Now."},
}
