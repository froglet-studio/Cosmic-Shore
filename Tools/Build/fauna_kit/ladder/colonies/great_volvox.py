"""The great Volvox (Giant: 20 to 30 crystals): the ball of cells grown to full size, a dotted globe with its young inside.

THE REAL ANIMAL: a mature Volvox carteri is a hollow sphere of some two thousand somatic cells, each netted by thin
bridges to about six neighbours, with around a dozen juvenile spheres turning inside her until her wall breaks and frees
them (Kirk 1998, Volvox: Molecular-Genetic Origins of Multicellularity, Cambridge UP). It rolls as it swims.
THE HYPERSEA'S: the Big Volvox (volvox.py) is the same animal young, eight cells caging two daughters. Grown, the wall is
twenty-four cells, whose dots close into a globe, and six daughters float inside, wide enough apart to fly between.

WHAT WITHERS: the daughters first (released one by one, the last stays), then the most crowded wall cell, the others
easing round the sphere to close the gap. Below twenty crystals it is a thinning globe; at ten it is a Volvox again.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

R = 230.0                    # the mother's radius (chosen: she clears the husks of her own cell, cell_kit/cells/volvox.py)
S = R / 40.0                 # a wall cell's scale: GreatVolvoxCell.SPHERE_R at that scale is R, so the strands lie on the sphere
SHELL = 24                   # wall cells at the top count; the other six crystals are daughters
SD = 7.6                     # a daughter's scale (chosen): a ball 91 across, a fifth of her mother
D_FRONT = 7.0 * SD           # VolvoxDaughter: its crystal is BALL_R + 1 ahead of its centre
NEST = 122.0                 # how far from the middle the daughters float: six directions of an octahedron, turned off the roll axis

# The roll (Drescher et al. 2009, Dancing Volvox, Phys. Rev. Lett. 102:168101; the waves: Brumley et al. 2012, Phys. Rev.
# Lett. 109:268102). A big colony turns slower than a small one: here one turn in 33 s, so a pilot can match her wall.
MOTION = {"kind": "roll", "frequency_hz": 0.12, "squeeze_share": 0.5, "roll_hz": 0.03, "roll_sway": 0.02, "pole_lag_cycles": 0.25,
          "formula": "the whole colony turns rigidly about z at roll_hz (colony.py); on top a wall cell sways roll_sway of the spacing along its tangent, "
                     "lag = phi / 2 pi + pole_lag_cycles * (1 - z / R) / 2: a shimmer that runs round the ball and from the front pole back",
          "source": "Drescher et al. 2009, Dancing Volvox, Phys. Rev. Lett. 102:168101; Brumley et al. 2012, Phys. Rev. Lett. 109:268102"}
COLONY = {"name": "Great volvox", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "volvox",
          "premise": "The fierce roller grown: a globe of netted dots, flagella out, six daughter globes turning inside it.",
          "science": "A mature Volvox: a hollow sphere of cells bridged each to about six neighbours, juvenile spheres inside until the wall breaks (Kirk 1998); it rolls about its axis as it swims (Drescher et al. 2009).",
          "motion": MOTION}


def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


def _relax(pts, steps):
    """Points on the unit sphere pushed apart (Thomson's problem, damped): the most even net for their number."""
    pts, keys = {k: list(v) for k, v in pts.items()}, sorted(pts)
    for _ in range(steps):
        nxt = {}
        for k in keys:
            f = [0.0, 0.0, 0.0]
            for o in keys:
                if o != k:
                    d = [pts[k][i] - pts[o][i] for i in range(3)]
                    n = max(1e-6, math.sqrt(sum(c * c for c in d)))
                    f = [f[i] + d[i] / n ** 3 for i in range(3)]
            nxt[k] = _unit([pts[k][i] + 0.004 * f[i] for i in range(3)])
        pts = nxt
    return {k: [round(c, 5) for c in v] for k, v in pts.items()}


def _sites():
    """{n: {id: unit position}} for the wall at n cells, from a spiral relaxed; the most crowded cell withers first."""
    golden, top = math.pi * (3 - math.sqrt(5)), {}
    for i in range(SHELL):
        z = 1 - (2 * i + 1) / SHELL
        top[f"c{i + 1:02d}"] = [math.sqrt(1 - z * z) * math.cos(golden * i), math.sqrt(1 - z * z) * math.sin(golden * i), z]
    out = {SHELL: _relax(top, 400)}
    for n in range(SHELL - 1, 0, -1):
        cur = out[n + 1]
        gone = min(cur, key=lambda k: (round(min((math.dist(cur[k], cur[o]) for o in cur if o != k), default=0.0), 4), cur[k][2], k))
        out[n] = _relax({k: v for k, v in cur.items() if k != gone}, 120)
    return out


SITES = _sites()


def _nest():
    """The daughters' centres: an octahedron tipped off the roll axis, so each sweeps its own ring as the mother rolls."""
    a = [_unit([1, 1, 1]), _unit([1, -1, 0]), _unit([1, 1, -2])]
    dirs = [a[0], [-c for c in a[0]], a[1], [-c for c in a[1]], a[2], [-c for c in a[2]]]
    return {f"d{i + 1}": tuple(round(NEST * c, 2) for c in d) for i, d in enumerate(dirs)}


DAUGHTERS = _nest()


def counts(c):
    """(wall cells, daughters) at c crystals: the daughters are released first, all but one, who stays to the end."""
    return (SHELL, c - SHELL) if c > SHELL else (max(1, c - 1), min(1, c - 1))


def layout(c):
    walls, daughters = counts(c)
    out = []
    for k, u in sorted(SITES[walls].items()):
        # one strand of each cell points at its nearest neighbour, so the net joins up
        near = min((v for o, v in SITES[walls].items() if o != k), key=lambda v: math.dist(u, v), default=[u[1], u[2], u[0]])
        d = sum(a * b for a, b in zip(u, near))
        side = _unit([near[i] - d * u[i] for i in range(3)])
        up = [u[1] * side[2] - u[2] * side[1], u[2] * side[0] - u[0] * side[2], u[0] * side[1] - u[1] * side[0]]
        out.append({"id": k, "part": "great_volvox_cell", "role": "cell", "p": [round(R * v, 2) for v in u], "q": CO.quat_facing(u, up),
                    "s": S, "chain": "wall", "u": round((1 - u[2]) / 2, 4)})
    for k in list(DAUGHTERS)[:daughters]:
        x, y, z = DAUGHTERS[k]
        out.append({"id": k, "part": "volvox_daughter", "role": "daughter", "p": [x, y, round(z + D_FRONT, 2)], "q": CO.quat_facing((0.0, 0.0, 1.0)),
                    "s": SD, "chain": "daughters", "u": 0.5})
    return out


def motion(c, sts):
    """The shimmer round the ball and from the front pole back (MOTION); a daughter nods half a cycle behind the wall."""
    spacing, out = R * math.sqrt(4 * math.pi / max(1, counts(c)[0])), {}
    for st in sts:
        x, y, z = st["p"]
        if st["role"] == "cell":
            phi = math.atan2(y, x)
            amp = MOTION["roll_sway"] * spacing * math.sqrt(max(0.0, 1 - (z / R) ** 2))
            out[st["id"]] = {"a": (-amp * math.sin(phi), amp * math.cos(phi), 0.0), "lag": (phi / (2 * math.pi)) % 1.0 + MOTION["pole_lag_cycles"] * (1 - z / R) / 2,
                             "tilt": 0.0, "hinge": (0.0, 0.0, 1.0)}
        else:
            out[st["id"]] = {"a": (0.0, 0.0, 0.0), "lag": 0.5, "tilt": 0.2, "hinge": (0.0, 0.0, 1.0)}
    return out


# What each crystal is made of (recipes.py; the first match wins). The wall is the ghost, the young are the weight.
EXPRESSES = ("Space", "Gold")
RECIPE = [
    ({"part": "volvox_daughter"}, "Mass", "Jade"),
    ({"part": "great_volvox_cell"}, "Space", "Gold"),
]
