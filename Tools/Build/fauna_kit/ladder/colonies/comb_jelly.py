"""Comb jelly (Giant: 20 to 30 crystals): a clear glass egg swimming mouth first, eight bold raised rows of comb
plates running down it from pole to mouth, and two great oral lobes reaching out ahead like cupped hands.

THE REAL ANIMAL: a lobate ctenophore, Mnemiopsis leidyi (the warty comb jelly): a transparent oval body, biradially
symmetric, with eight meridional comb rows (two in each quadrant) of transverse plates of fused cilia, an apical
sense organ (a statocyst) at the aboral pole, four auricles beside the mouth, and two large oral lobes that flank
the mouth and reach beyond it (from memory, not looked up: Mayer 1912, Ctenophores of the Atlantic Coast of North
America; Tamm 2014, Cilia and the life of ctenophores, Invertebrate Biology 133:1). The comb plates beat in
metachronal waves down each row and the rainbow running along them is diffraction of light by the plates, not
bioluminescence; it swims oral end first. A child draws: a see-through egg with stripes of rainbow dashes, two
flaps at the front.
THE HYPERSEA'S, exaggerated (Garrett, 2026-12-13: "exaggerated in just the right places"): the rows stand up out
of the egg as tall fins crested with plates, each row three members long, running nearly pole to mouth; the
lobes are as long and as broad as the body itself. One member a crystal, 30 at the top: the body (mouth and gut,
the egg's glass), 24 row stretches (8 rows x 3; each crystal in the glass under its row, on its canal), 2 lobes, 2 auricle pairs, the apical organ.

WHAT WITHERS (ORDER): the auricles first (30 -> 28); then the rows shorten from the aboral pole (the eight pole
stretches, opposite rows first, 28 -> 20); then the apical organ (20 -> 19); then the rows shorten from the mouth
(19 -> 11). At 11 (one above hurt_to) it is still the animal: the egg, eight rows (one stretch each, round its
widest girth) and both lobes. Then the rows go in opposite pairs to 3 (the egg and its two lobes), one lobe, and
the body is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 11.0                    # a Giant's member scale (chosen): the egg is 484 u long, about 940 u with its lobes (the Lion's mane is 1,730 u with its tentacles)
E, R, MOUTH = 44.0, 16.0, 4.0     # parts/comb_jelly_body.py: the egg's length, widest radius and mouth rim (body units)
ROW_AT = [22.5 + 45.0 * k for k in range(8)]   # two rows in each quadrant, on the body's canal staves
ROW_DEPTH, ROW_HALF = 4.5, 7.0    # parts/comb_jelly_row.py: how deep under the surface a row's crystal sits, and each half-row's length
ROW_S = 1.0 * S
SEG_AT = (0.22, 0.48, 0.74)       # where each row's three stretches sit along the meridian (share of its arc, mouth = 0): r*_0 oral, r*_1 middle, r*_2 aboral
LOBE_AT = (0.0, 180.0)            # the lobes flank the mouth in the plane between the row pairs (chosen)
LOBE_ROOT_T = 0.03                # where a lobe joins the egg (share from mouth to pole)
LOBE_OUT = 20.0                   # degrees each lobe leans out from the axis: the two open like lips ahead of the mouth (chosen)
LOBE_L = 38.0                     # parts/comb_jelly_lobe.py
AURICLE_AT = (90.0, 270.0)        # between the lobes, on the narrow sides
ROUND = [0, 4, 2, 6, 1, 5, 3, 7]  # opposite rows first, round and round
APEX_S = 0.7 * S                  # the apical organ is small (chosen)


def radius(t):
    t = min(1.0, max(0.0, t))
    return max(MOUTH * (1 - t) ** 2, R * math.sin(math.pi * t) ** 0.5 * (1.0 + 0.1 * (t - 0.5)))


def surface(t):
    return radius(t), -1.0 - (E - 1.0) * t


def _meridian():
    """The egg's meridian sampled finely: [(t, r, z, arclength)], body units."""
    out, s, prev = [], 0.0, None
    for i in range(801):
        t = i / 800
        r, z = surface(t)
        if prev:
            s += math.hypot(r - prev[0], z - prev[1])
        out.append((t, r, z, s))
        prev = (r, z)
    return out


MER = _meridian()
MER_LEN = MER[-1][3]


def at_share(f):
    """(r, z, normal (dr, dz)) on the meridian a share f of its arclength from the mouth."""
    want = f * MER_LEN
    i = next(k for k in range(1, len(MER)) if MER[k][3] >= want)
    _, r0, z0, _ = MER[i - 1]
    _, r1, z1, _ = MER[i]
    tr, tz = r1 - r0, z1 - z0
    n = math.hypot(tr, tz) or 1.0
    return r1, z1, (-tz / n, tr / n)       # the outward normal (the tangent turned toward the outside)


def _order():
    o = ["aur0", "aur1"]
    o += [f"r{k}_2" for k in ROUND]            # 28 -> 20: the rows shorten from the pole
    o += ["apex"]                               # 20 -> 19
    o += [f"r{k}_0" for k in ROUND]            # 19 -> 11: then from the mouth
    o += [f"r{k}_1" for k in ROUND]            # 11 -> 3: the rows go in opposite pairs
    o += ["lobe1", "lobe0"]                     # 3 -> 1: the lobes; the body (the egg) is the last
    return o


ORDER = _order()
assert len(ORDER) == 29 and len(set(ORDER)) == 29

# How it moves (science, and what is chosen). A ctenophore swims by its comb plates: each plate beats with a fast
# effective stroke toward the aboral pole, so the animal goes oral end first, and the beat runs down each row as a
# metachronal wave from the aboral end toward the mouth (antiplectic); the apical organ's balancers pace the rows
# (Tamm 2014, Invertebrate Biology 133:1). Plates of Mnemiopsis beat at about 10 to 20 Hz and the waves run along a
# row at a few cm/s (from memory, not looked up; Matsumoto 1991, J. Zool. 224:463, for Mnemiopsis swimming kinematics,
# not looked up). That beat is far too fast to draw, so the crest's own `sway` (the comb design's cilia) carries it,
# and the colony shows the WAVE at a chosen 0.6 Hz: each row stretch rocks about the azimuth (its plates tipping
# toward the pole) by 0.1 rad with a small heave along the meridian, its lag set by its place on the meridian so the
# wave runs pole to mouth, one third of a cycle a stretch (chosen); the eight rows beat in step (one apical organ).
# The lobes narrow and spread with the same clock (squeezed across to 0.86, chosen: a lobe's crystal is at its free
# edge, so a tilt would swing its root off the body; it does not tilt); the auricles flicker a quarter cycle later.
# The rows' rock is about each stretch's crystal, which sits in the glass under it, so the crest slides a little
# along the meridian as the plates tip: the wave reads as stretches stroking one after another, pole to mouth. One station gets ONE sine: a plate cannot recover faster than it strokes.
MOTION = {"kind": "wave", "frequency_hz": 0.6, "squeeze_share": 0.3,
          "rows": {"tilt_rad": 0.1, "heave": 0.05, "lag_per_stretch": 0.33,
                   "formula": "row stretch at meridian share f rocks about its azimuthal tangent by 0.1 cos(2 pi x) and heaves 0.05 x its half-row along the meridian; lag = (1 - f) x 0.33 / 0.26: the wave runs from the pole to the mouth"},
          "lobes": {"tilt_rad": 0.0, "sq": [1.0, 0.86], "lag": 0.0},
          "auricles": {"tilt_rad": 0.06, "lag": 0.25},
          "source": "Tamm 2014, Cilia and the life of ctenophores, Invertebrate Biology 133:1 (metachronal waves, antiplectic, apical organ pacing; from memory); comb plate beat 10 to 20 Hz from memory, not looked up; display rate and amplitudes chosen"}

COLONY = {"name": "Comb jelly", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "volvox",
          "premise": "A glass egg swimming mouth first, eight raised rows of beating comb plates running down it with rainbow light, two great lobes reaching ahead like cupped hands.",
          "science": "A lobate ctenophore (Mnemiopsis): eight meridional rows of ciliary comb plates beating in metachronal waves (the rainbow is diffraction), an apical statocyst, two oral lobes; it swims mouth first.",
          "motion": MOTION}


def _azim(deg):
    a = math.radians(deg)
    return (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)


def _rows():
    out = {}
    for k, deg in enumerate(ROW_AT):
        rad, tan = _azim(deg)
        for j, f in enumerate(SEG_AT):
            r, z, (nr, nz) = at_share(f)
            n = (rad[0] * nr, rad[1] * nr, nz)
            base = (rad[0] * r * S, rad[1] * r * S, z * S)
            p = [round(base[i] - n[i] * ROW_DEPTH * ROW_S, 2) for i in range(3)]
            out[f"r{k}_{j}"] = {"id": f"r{k}_{j}", "part": "comb_jelly_row", "role": "limb", "p": p, "q": CO.quat_facing([-v for v in n], tan),
                                "s": ROW_S, "chain": f"row{k}", "u": round(1.0 - f, 4)}
    return out


def _lobes():
    out = {}
    for j, deg in enumerate(LOBE_AT):
        rad, tan = _azim(deg)
        r, z = surface(LOBE_ROOT_T)
        lean = math.radians(LOBE_OUT)
        d = (rad[0] * math.sin(lean), rad[1] * math.sin(lean), math.cos(lean))
        root = (rad[0] * r * S, rad[1] * r * S, z * S)
        p = [round(root[i] + d[i] * LOBE_L * S, 2) for i in range(3)]
        out[f"lobe{j}"] = {"id": f"lobe{j}", "part": "comb_jelly_lobe", "role": "fin", "p": p, "q": CO.quat_facing(d, tan),
                           "s": S, "chain": "lobes", "u": 0.0}
    return out


def _auricles():
    out = {}
    for j, deg in enumerate(AURICLE_AT):
        rad, tan = _azim(deg)
        lean = math.radians(20.0)
        d = (rad[0] * math.sin(lean), rad[1] * math.sin(lean), math.cos(lean))
        root = (rad[0] * (MOUTH + 3.0) * S, rad[1] * (MOUTH + 3.0) * S, -2.0 * S)
        p = [round(root[i] + d[i] * 16.0 * S, 2) for i in range(3)]
        out[f"aur{j}"] = {"id": f"aur{j}", "part": "comb_jelly_auricle", "role": "fin", "p": p, "q": CO.quat_facing(d, rad),
                          "s": S, "chain": "auricles", "u": 0.0}
    return out


ALL = {"body": {"id": "body", "part": "comb_jelly_body", "role": "head", "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "s": S,
                "chain": "body", "u": 0.0},
       "apex": {"id": "apex", "part": "comb_jelly_apex", "role": "body", "p": [0.0, 0.0, round(-(E - 0.4) * S - 9.0 * APEX_S, 2)],
                "q": CO.quat_facing((0.0, 0.0, -1.0)), "s": APEX_S, "chain": "body", "u": 1.0}}
ALL.update(_rows())
ALL.update(_lobes())
ALL.update(_auricles())
assert len(ALL) == 30


def layout(c):
    have = ["body"] + ORDER[len(ORDER) - (c - 1):] if c > 1 else ["body"]
    return [dict(ALL[k]) for k in sorted(have)]


def motion(c, sts):
    out, M = {}, MOTION
    for st in sts:
        m = CO.quat_matrix(st["q"])
        x_ax = (m[0][0], m[1][0], m[2][0])
        y_ax = (m[0][1], m[1][1], m[2][1])
        if st["part"] == "comb_jelly_row":
            f = SEG_AT[int(st["id"].split("_")[1])]
            amp = M["rows"]["heave"] * ROW_HALF * st["s"]
            out[st["id"]] = {"a": tuple(v * amp for v in y_ax), "lag": round((1.0 - f) * M["rows"]["lag_per_stretch"] / 0.26, 4),
                             "tilt": M["rows"]["tilt_rad"], "hinge": x_ax}
        elif st["part"] == "comb_jelly_lobe":
            out[st["id"]] = {"tilt": M["lobes"]["tilt_rad"], "hinge": x_ax, "sq": tuple(M["lobes"]["sq"]), "lag": M["lobes"]["lag"]}
        elif st["part"] == "comb_jelly_auricle":
            out[st["id"]] = {"tilt": M["auricles"]["tilt_rad"], "hinge": y_ax, "lag": M["auricles"]["lag"]}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins. Space leads (the glass egg, the veils of the lobes, the fins of the rows that throw rainbow
# light); Time is second (the beating: the middle stretch of every row, where the wave runs strongest, and the
# flickering auricles). Blue paints the glass; Jade the rows' pole ends and the auricles; the statolith is Gold.
EXPRESSES = ("Space", "Blue")
RECIPE = [
    ({"part": "comb_jelly_apex"}, "Mass", "Gold"),          # the statolith: a dense weight that knows where down is
    ({"part": "comb_jelly_auricle"}, "Time", "Jade"),       # the auricles flicker: a feeding current
    ({"id": r"r\d_1"}, "Time", "Blue"),                     # the middle of every row: the beating wave's engine
    ({"id": r"r\d_2"}, "Space", "Jade"),                    # the rows' pole ends: jade tips
    ({"part": "comb_jelly_row"}, "Space", "Blue"),          # the rows' mouth ends: fins of light
    ({"part": "comb_jelly_lobe"}, "Space", "Blue"),         # the great lobes: veils
    ({"part": "comb_jelly_body"}, "Space", "Blue"),         # the clear egg
]
