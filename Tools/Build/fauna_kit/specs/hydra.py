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
import math  # noqa: E402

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

arms = [K.find(limbs, f"Arm{k}") for k in range(N)]
buds = [K.find(limbs, f"Bud{k}") for k in range(N)]


def unfurl():
    """TIME, the unfurl: the net let go. From each arm's tip a long streamer is flung out and back, five ribbons
    spinning off the star. The body is the body."""
    add = []
    for k, a in enumerate(K.angles(N)):
        r0, z0 = K.rz(arms[k]["to"])
        P = lambda r, z, a=a: K.polar(r, a + 0.21, z)        # the arm's tip already curls 12 degrees round
        add.append(K.grown(f"Stream{k}", arms[k]["name"], [arms[k]["to"], P(50.0, -17.0), P(56.0, -21.0), P(61.0, -25.0), P(66.0, -29.0)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.7 * k}))
    return {"feeling": "the unfurl: joy. Five streamers spin off the star of its arms.", "add": add}


def sickle():
    """CHARGE, the sickle: each arm's tip grows a great curved blade that sweeps out and forward, and thorns stand
    round every arm. The waiting net is now a ring of knives."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a + 0.21, z)
        add.append(K.grown(f"Sickle{k}", arms[k]["name"], [arms[k]["to"], P(51.0, -12.0), P(57.0, -8.0), P(59.0, -3.5), P(56.0, -0.5)],
                           girth=(0.45, 0.05), design="spar", barbs=False))
        change[arms[k]["name"]] = {"barbs": {"count": 8, "length": [2.2, 0.7], "angle": 62.0, "sides": 2, "dir": "tangent", "flutter": 0.1}}
    return {"feeling": "the sickle: a beautiful threat. Each arm ends in a forward-curved blade.",
            "add": add, "change": change}


def reef():
    """MASS, the reef: braces join each arm to the next half way out, a pentagon of struts, and each bud spreads a
    short broad fan. Old and anchored, a polyp grown into coral."""
    import math
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        nxt = arms[(k + 1) % N]
        p, q = K.along(arms[k], 0.45)[0], K.along(nxt, 0.45)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(2)] + [(p[2] + q[2]) / 2 - 1.5]
        brace = K.grown(f"Brace{k}", arms[k]["name"], [p, mid, q], girth=(0.45, 0.35), design="rib", step=2.0)
        brace["to_limb"] = nxt["name"]
        add.append(brace)
        r0, z0 = K.rz(buds[k]["to"])
        W = lambda r, z, d, a=a: K.polar(r, a + math.radians(d), z)
        for side, d in (("A", 1.0), ("B", -1.0)):
            add.append(K.grown(f"Fan{k}{side}", buds[k]["name"], [W(r0, z0, 0.0), W(r0 + 3.0, z0 - 2.0, 14.0 * d), W(r0 + 5.0, z0 - 4.0, 22.0 * d)],
                               girth=(0.45, 0.3), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"Fan{k}A", "b": f"Fan{k}B", "across": 5})
    return {"feeling": "the reef: calm and old. Braced arm to arm, its buds fanned like coral.",
            "add": add, "membranes": webs}


def drift():
    """SPACE, the drift: a few long threads hang from the tip and the middle of each arm and drift behind it, apart.
    The net let out into the dark, catching nothing."""
    add = []
    for k, a in enumerate(K.angles(N)):
        for i, (t, drop) in enumerate(((0.55, 22.0), (1.0, 17.0))):
            at = K.along(arms[k], t)[0]
            r0, z0 = K.rz(at)
            b = math.atan2(at[1], at[0])
            P = lambda r, z, b=b: K.polar(r, b, z)
            add.append(K.grown(f"Drift{k}{i}", arms[k]["name"], [at, P(r0 + 1.5, z0 - drop * 0.35), P(r0 - 0.5, z0 - drop * 0.7), P(r0 + 1.0, z0 - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 4.0, "waves": 1.4, "phase": 0.6 * k + 0.5 * i}))
    return {"feeling": "the drift: lonely. Threads hang from its arms, a net that catches nothing.",
            "add": add}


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
    "forms": {"Time": unfurl(), "Charge": sickle(), "Mass": reef(), "Space": drift()},
    "possession": {"top_speed": 18.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "suction": {"shape": "all"}, "body_radius": 22.0, "aim_cone": 160.0,
                   "feel": "Barely moves: drift into place and let the five long arms sting whatever comes near, on any side."},
}
