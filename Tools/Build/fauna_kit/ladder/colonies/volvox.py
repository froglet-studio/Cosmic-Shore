"""Volvox (Big: 3 to 10 crystals): a hollow ball whose wall is a net of cells, each with two flagella out, joined to
its neighbours by strands; inside, one or two daughter balls. The whole ball rolls about its travel axis.

THE REAL ANIMAL: Volvox (Linnaeus 1758: "fierce roller") is a green alga colony: a hollow sphere of glycoprotein
with hundreds to tens of thousands of small biflagellate somatic cells in its surface, joined by cytoplasmic
bridges, and a few large reproductive cells inside whose embryos become juvenile spheres INSIDE the mother, freed
when her wall breaks down (Kirk 1998, Volvox: Molecular-Genetic Origins of Multicellularity, Cambridge UP). It swims
anterior pole first, ROLLING about that axis, because each cell's flagella beat slightly tilted; the beats along the
surface are not in step but run as metachronal waves from the anterior pole to the posterior (Brumley, Polin,
Pedley and Goldstein 2012, Phys. Rev. Lett. 109:268102; Drescher, Leptos, Tuval, Ishikawa, Pedley and Goldstein 2009,
Phys. Rev. Lett. 102:168101). A child draws: a big dotted ball with smaller balls inside.
THE HYPERSEA'S: one cell is one crystal (hundreds become at most ten), each a woven cup sunk in the wall with two
flagella out, its strands laid along the mother's sphere so the cells together draw the globe; one or two daughter
balls float in the posterior half.

WHAT WITHERS: a daughter first (10 -> 9: she is "released"), then the wall cell whose loss leaves the ball most
even (the most crowded), the survivors easing round the sphere to close the gap, so it stays a ball as long as it
can: 8 cells, 7, 6, 5, 4, 3 (a triangle round the side view's great circle, the daughter inside). The daughters are
what make Volvox Volvox, so the last one stays to the very end (round 3): at 3 two wall cells face each other across
her, their strands arcing round her like a cage; at 2 one cell cups her in its strands; at 1 the last cell is alone,
the small flagellate it becomes.
"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 5.0                     # a wall cell's scale (chosen): the ball is 400 u across
R = 40.0 * S                # the mother's radius: VolvoxCell.SPHERE_R at that scale, so each cell's strands lie on her sphere
SHELL = 8                   # wall cells at the top count; the other two crystals are daughters
SD = 1.9 * S                # a daughter's scale (chosen): each ball a third of the mother across
DAUGHTERS = {"d1": (0.0, 13.0 * S, -4.0 * S), "d2": (0.0, -13.0 * S, -4.0 * S)}     # daughter centres (chosen): side by side, posterior half
D_FRONT = 7.0 * SD           # VolvoxDaughter: its crystal is BALL_R + 1 ahead of its centre
CUP_PULL = 0.5             # chosen: with one cell left, the daughter sits this share of the radius toward it, inside its cup of strands
EQUATOR_PULL = 0.18         # chosen: a weak pull toward the plane round the travel axis, so the last three cells are a ring about it

# How it moves (science, and what is chosen). Volvox swims anterior pole first at a few body lengths a second and
# rolls about that axis. Drescher et al. 2009 (Phys. Rev. Lett. 102:168101) measured V. carteri colonies of about
# 0.4 to 0.8 mm swimming at about 0.1 to 0.3 mm/s and spinning at roughly 1 to 2 rad/s about the anterior-posterior
# axis (from memory, not looked up); flagella beat at about 30 Hz (from memory, not looked up). That the beats run as
# metachronal waves front pole to back IS looked up (PubMed: Brumley et al. 2012, doi 10.1103/PhysRevLett.109.268102;
# Brumley et al. 2015, J. R. Soc. Interface 12:20141358, doi 10.1098/rsif.2014.1358).
# The beat is far too fast to draw, so the flagella's own `sway` carries them. THE ROLL (round 3): colony.py turns
# the whole colony as one rigid body about its travel axis at motion.roll_hz, so roll_hz = 0.25 (1.6 rad/s, inside
# Drescher et al.'s band, from memory) carries every cell and daughter round together and no strand leaves the
# sphere. The travelling sway that stood in for the roll before (0.08 of the spacing, which slid the cells without
# turning them, so their strands slipped off the sphere) is cut to a small shimmer, ROLL_SWAY 0.015 of the spacing
# (chosen), kept only to show the metachronal wave: phase set by azimuth round the axis and by the distance from the
# front pole (the 0.25-cycle pole lag is chosen).
MOTION = {"kind": "roll", "frequency_hz": 0.25, "squeeze_share": 0.5, "roll_hz": 0.25, "roll_rad_per_s": round(2 * math.pi * 0.25, 2),
          "roll_sway": 0.015, "pole_lag_cycles": 0.25,
          "formula": "the whole colony turns rigidly about z at roll_hz (colony.py); on top, a wall cell at azimuth phi about the travel axis and height z on the sphere: a = roll_sway * spacing along its tangent round the axis; "
                     "lag = phi / 2 pi + pole_lag_cycles * (1 - z / R) / 2: the sway runs round the ball (the roll) and from the front pole back (the metachronal wave)",
          "source": "Drescher et al. 2009, Dancing Volvox, Phys. Rev. Lett. 102:168101; Brumley et al. 2012, Hydrodynamic synchronization and metachronal waves on the surface of the colonial alga Volvox carteri, Phys. Rev. Lett. 109:268102; Brumley et al. 2015, Metachronal waves in the flagellar beating of Volvox and their hydrodynamic origin, J. R. Soc. Interface 12:20141358"}

COLONY = {"name": "Volvox", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "buds": True, "symmetry": 2, "becomes": "small fauna (one flagellate cell)",
          "premise": "The fierce roller: a hollow ball of cells netted together by strands, flagella out, daughter balls growing inside it.",
          "science": "A hollow sphere of biflagellate cells joined by cytoplasmic bridges, juvenile spheres inside (Kirk 1998); it rolls about its anterior-posterior axis as it swims, the flagellar beat running in metachronal waves from the front pole back (Drescher et al. 2009; Brumley et al. 2012).",
          "motion": MOTION}


def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


def _relax(pts, steps=400, rate=0.02):
    """Points on the unit sphere pushed apart (1/d^2) with a weak pull toward the equator: Thomson's problem, damped."""
    pts = {k: list(v) for k, v in pts.items()}
    keys = sorted(pts)
    for _ in range(steps):
        nxt = {}
        for k in keys:
            f = [0.0, 0.0, 0.0]
            for o in keys:
                if o != k:
                    d = [pts[k][i] - pts[o][i] for i in range(3)]
                    n = max(1e-6, math.sqrt(sum(c * c for c in d)))
                    f = [f[i] + d[i] / n ** 3 for i in range(3)]
            f[2] -= EQUATOR_PULL * pts[k][2]
            nxt[k] = _unit([pts[k][i] + rate * f[i] for i in range(3)])
        pts = nxt
    return {k: [round(c, 5) for c in v] for k, v in pts.items()}


def _sites():
    """{n: {id: unit position}} for n = SHELL down to 1, and the wall cells' wither order."""
    h = 0.42
    top = {}
    for i in range(SHELL):
        ring = i // 4
        a = math.radians(90.0 * (i % 4) + 45.0 * ring)
        z = h if ring == 0 else -h
        rr = math.sqrt(1 - z * z)
        top[f"c{i + 1}"] = [rr * math.cos(a), rr * math.sin(a), z]
    out = {SHELL: _relax(top)}
    order = []
    for n in range(SHELL - 1, 0, -1):
        cur = out[n + 1]
        # the most crowded cell goes: the smallest distance to its nearest neighbour (ties: the rearmost, then by id)
        def crowd(k):
            return (min(math.dist(cur[k], cur[o]) for o in cur if o != k) if len(cur) > 1 else 0.0, cur[k][2], k)
        gone = min(cur, key=crowd)
        order.append(gone)
        left = {k: v for k, v in cur.items() if k != gone}
        if n >= 4:
            out[n] = _relax(left)
        elif n == 3:        # the wall opens to a triangle of three round one great circle through the travel axis (the side
            # view's plane), each cell eased to its nearest place on it in its own order round that circle; it still rolls about z
            ks = sorted(left, key=lambda k: math.atan2(left[k][1], left[k][2]))
            best = None
            for step in range(360):
                t0 = math.radians(step)
                pos = {k: [0.0, math.sin(t0 + 2 * math.pi * i / 3), math.cos(t0 + 2 * math.pi * i / 3)] for i, k in enumerate(ks)}
                cost = max(math.dist(pos[k], left[k]) for k in ks)
                if best is None or cost < best[0] - 1e-9:
                    best = (cost, pos)
            out[n] = {k: [round(c, 5) for c in v] for k, v in best[1].items()}
        elif n == 2:        # two cells face each other across the ball on the same great circle, the last daughter
            # between them: their strands arc round her from both sides, a cage (the pair turned to move least)
            ks = sorted(left)
            best = None
            for step in range(360):
                t0 = math.radians(step)
                for flip in (0, 1):
                    pos = {k: [0.0, math.sin(t0 + math.pi * ((i + flip) % 2)), math.cos(t0 + math.pi * ((i + flip) % 2))] for i, k in enumerate(ks)}
                    cost = max(math.dist(pos[k], left[k]) for k in ks)
                    if best is None or cost < best[0] - 1e-9:
                        best = (cost, pos)
            out[n] = {k: [round(c, 5) for c in v] for k, v in best[1].items()}
        else:               # one cell is left, where it was, cupping the last daughter (and at 1 crystal, alone)
            out[n] = left
    return out, order


SITES, WALL_ORDER = _sites()


def counts(c):
    """(wall cells, daughters) at c crystals: d2 is released at 10 -> 9; the daughters are what make Volvox Volvox, so
    d1 stays to the very end: 3 = two wall cells caging her, 2 = one cell cupping her, 1 = the last cell alone."""
    if c >= 10:
        return SHELL, 2
    if c >= 2:
        return c - 1, 1
    return 1, 0


def daughter_at(k, walls):
    """A daughter's centre: side by side in the posterior half while the wall is a ball; with two wall cells or fewer,
    the last one sits where the two cells' strands meet round her: the ball's middle (2), or under the last cell's
    cup, a little toward it (1)."""
    if walls >= 3:
        return DAUGHTERS[k]
    if walls == 2:
        return (0.0, 0.0, 0.0)
    u = SITES[1][next(iter(SITES[1]))]
    return tuple(CUP_PULL * R * v for v in u)


def layout(c):
    walls, daughters = counts(c)
    out = []
    for k, u in sorted(SITES[walls].items(), key=lambda kv: kv[0]):
        side = _unit([-u[1], u[0], 0.0]) if abs(u[2]) < 0.97 else [1.0, 0.0, 0.0]      # the flagella beat round the roll
        out.append({"id": k, "part": "volvox_cell", "role": "cell", "p": [round(R * v, 2) for v in u], "q": CO.quat_facing(u, side),
                    "s": S, "chain": "wall", "u": round((1 - u[2]) / 2, 4)})
    for k in ("d1", "d2")[:daughters]:
        cx, cy, cz = daughter_at(k, walls)
        out.append({"id": k, "part": "volvox_daughter", "role": "daughter", "p": [cx, cy, round(cz + D_FRONT, 2)], "q": CO.quat_facing((0.0, 0.0, 1.0)),
                    "s": SD, "chain": "daughters", "u": 0.5})
    return out


def motion(c, sts):
    """The roll's wave round the ball and the metachronal lag from the front pole (see MOTION)."""
    walls = [st for st in sts if st["role"] == "cell"]
    if len(walls) > 1:
        spacing = min(math.dist(a["p"], b["p"]) for a, b in itertools.combinations(walls, 2))
    else:
        spacing = R
    out = {}
    for st in sts:
        x, y, z = st["p"]
        if st["role"] == "cell":
            phi = math.atan2(y, x)
            tan = (-math.sin(phi), math.cos(phi), 0.0)
            amp = MOTION["roll_sway"] * spacing * math.sqrt(max(0.0, 1 - (z / R) ** 2))
            out[st["id"]] = {"a": tuple(amp * t for t in tan), "lag": (phi / (2 * math.pi)) % 1.0 + MOTION["pole_lag_cycles"] * (1 - z / R) / 2,
                             "tilt": 0.0, "hinge": (0.0, 0.0, 1.0)}
        else:   # a daughter turns slowly inside her mother: a small sway round the axis, half a cycle behind the wall
            out[st["id"]] = {"a": (0.0, 0.0, 0.0), "lag": 0.5, "tilt": 0.25, "hinge": (0.0, 0.0, 1.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Space", "Jade")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "volvox_daughter"}, "Mass", "Gold"),   # the daughter colonies inside: dense, heavy, the next generation
    ({"id": "c[37]"}, "Space", "Gold"),              # two cells of the wall wear the daughters' colour, so the sphere rolls a gold stripe
    ({"part": "volvox_cell"}, "Space", "Jade"),      # the hollow sphere of cells: Space, the ghost
]
