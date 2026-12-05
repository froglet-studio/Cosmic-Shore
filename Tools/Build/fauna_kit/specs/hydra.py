"""The Hydra: a stalked polyp of the HyperSea, a slender stalk crowned by a ring of very long stinging arms.

THE REAL ANIMAL (Hydra): a child draws a stick with a little star of long noodles on top, and a bump budding off its
side. It hardly moves: it hangs on its stalk, arms spread wide, and waits; anything that brushes an arm is stung and
the arms fold it into the mouth.
THE HYPERSEA'S: (1) a stick, a star of long noodles, a bud. (2) almost still: the arms drift and slowly curl.
(3) no hull is a polyp. (4) with no up, the stalk goes ON the axis behind (its basal disc carries the sting), the ring of
arms is already radial - five of them round the hypostome, flung out flat and wide like a net, not cupped like
the Plume's feathered arms - and the bud is repeated: five little side-polyps on short sideways stalks mid-stem.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5

hypo = K.grown("Hypostome", None, [[0, 0, -1.6], [0, 0, -3.5], [0, 0, -5.5], [0, 0, -7.0]], girth=(1.7, 0.9),
               design="core", sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
stalk = K.grown("Stalk", "Hypostome", [[0, 0, -7.0], [0, 0, -14.0], [0, 0, -21.0], [0, 0, -27.0]], girth=(1.0, 0.5),
                design="spar", sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
disc = K.grown("Disc", "Stalk", [[0, 0, -27.0], [0, 0, -29.0], [0, 0, -31.0]], girth=(0.5, 0.15), design="spar")
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.polar(r, a + 12.0, z)           # the arm curls a little round as it reaches
    arm = K.grown(f"Arm{k}", "Hypostome", [P(1.4, -3.0), P(12.0, -2.0), W(24.0, -3.5), P(35.0, -7.0),
                                           W(43.0, -13.0)],
                  girth=(0.6, 0.12), design="whip", sway={"dir": "tangent", "amp": 3.0, "waves": 1.1, "phase": 0.7 * k})
    limbs.append(arm)
    # the bud: a small polyp on a sideways stalk mid-stem, its own three-armed starlet
    bud = K.grown(f"Bud{k}", "Stalk", [P(0.8, -16.0), P(5.0, -17.0), P(9.0, -16.5), P(12.0, -18.0)], girth=(0.6, 0.25),
                  design="spar", sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
    limbs.append(bud)
    # nematocyst batteries on the arms, outermost first
    at, axis = K.along(arm, 0.8)
    prisms.append({"name": f"Cnida{k}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
    at, axis = K.along(bud, 0.75)
    prisms.append({"name": f"Budlet{k}", "spindle": bud["name"], "kind": "health", "at": at, "size": [0.6, 1.2, 2.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Disc", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Hydra",
    "premise": "A Hydra: a stalked polyp grown round its Etherion, a ring of five very long stinging arms spread flat as "
               "a net and a stem budding five little polyps. It is for patience: the hunter that waits.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hydra (freshwater polyp)", "kept": ["the slender stalk", "the ring of long stinging arms",
                                                         "budding", "the near-still wait"],
              "changed": ["the stalk trails on the travel axis", "five buds round the stem: no up", "the basal disc carries a sting"],
              "vessel": "no hull is a polyp"},
    "spindles": [hypo, stalk] + limbs + [disc],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 18.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "suction": {"shape": "all"}, "body_radius": 22.0, "aim_cone": 160.0,
                   "feel": "Barely moves: drift into place and let the five long arms sting whatever comes near, on any side."},
}
