"""Cathedral Medusa (Kaiju: 50 to 100 crystals): a colossal jellyfish, the grand version of every medusa in the
HyperSea: a vast pulsing bell built like a cathedral's vault, a rim of sixteen lobes that folds in at every beat,
four frilled oral arms hanging from its centre, and a curtain of sixteen very long trailing tentacles.

THE REAL ANIMAL: a scyphozoan medusa, at the scale of the largest (Cyanea capillata, the lion's mane, whose bell
reaches about 2 m and whose tentacles trail tens of metres; Chrysaora, the sea nettles, for the long spiralled oral
arms): a domed bell of jelly crossed by radial canals, its margin cut into lappets, a manubrium under the bell's
centre opening into four oral arms, and marginal tentacles hanging between the lappets (from memory, not looked up:
Arai 1997, A Functional Biology of Scyphozoa). A child draws: a big dome, a wavy rim, frilly ribbons in the middle,
long strings trailing behind.
THE HYPERSEA'S, the cathedral (deliberately bonkers where it is not science): the bell is TALL, an octagonal vault on
straight walls with a flaring rim, like a church bell or a cathedral's dome, a third of a cell high and most of a
cell across, so it is the first and biggest thing you see (the Lion's mane's flat saucer and the Comb jelly's egg
are both a small head on a long body; this one is a building). One member a crystal, 100 at its top: the crown (the
summit cap), 8 vault panels, 8 wall panels scalloped at the foot, 16 lobes (two under each wall panel), a
manubrium of 3, 4 oral arms of 4 reaches, 16 tentacles of 3 reaches, one hung at every notch between two lobes.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the dome (crown, vault, wall: great_medusa_crown, _vault, _wall);
the wavy rim (the lobes, great_medusa_lobe, and the walls' scalloped hems); the long hair behind (the tentacle
curtain, great_medusa_tent) with the frilly ribbons inside it (great_medusa_arm).

WHAT WITHERS (ORDER): the tentacles shorten from their tips, opposite ones first, round and round (100 -> 84); the
arms' tips (-> 80); the tentacles again (-> 64); the arms (-> 60); every other lobe (-> 52); the manubrium's end;
the arms (-> 47); the other lobes (-> 39); the manubrium; then the tentacles at the facets' middles (-> 30). At 31
(one above hurt_to) it is still the animal: the whole bell with its scalloped hem, four short arms and nine
tentacles. At 30 it is the whole bell, four arms and eight tentacles, the shape it hands to the Lion's mane. Below
that the tentacles, the arms, the manubrium, the walls and the vault go; the crown is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
BELL_S = 2.9 * K            # the bell's members (crown, vault, wall, lobes): a cathedral (chosen)
STALK_S = 2.9 * K
ARM_S = 4.5 * K
TENT_S = 2.8 * K
ARM_TAPER = 0.72            # each reach of an arm is this share of the one before: its width runs on from the last (parts/great_medusa_arm.py TAPER)
# The bell's profile at a facet's middle (apothem, z) in the bell members' own units (parts/great_medusa_*.py), so
# the colony's u are these times BELL_S: the cap's rim, the vault's foot, the wall's foot.
CAP, VAULT, WALL = [(r * BELL_S, z * BELL_S) for r, z in ((41.53, -13.12), (69.94, -53.68), (72.84, -98.99))]
COS8 = math.cos(math.radians(22.5))
PANELS = 8
PANEL_AT = [22.5 + 45.0 * j for j in range(PANELS)]      # facets' middles; the crown's corner staves are at 0, 45, 90 ...
LOBE_FLARE = 24.0           # degrees out from straight back: the rim flares like a church bell's lip (chosen)
LOBE_X, LOBE_Z = 15.1, -49.8          # where a lobe hangs: the middle of a scallop of the wall's hem (parts/great_medusa_wall.py, scale 1)
TENTACLES, REACHES = 16, 3
TENT_IN = 4.8 * BELL_S      # a tentacle hangs this far inside the rim (u)
TENT_TILT = [5.0, 1.5, -1.0]           # degrees out from straight back, by reach: the curtain flares, then hangs and gathers (chosen)
TENT_SPIN = 4.0             # degrees each reach winds round the axis: the curtain twists a little as it trails (chosen)
ARMS, ARM_REACHES = 4, 4
ARM_AT = [22.5 + 90.0 * k for k in range(ARMS)]
ARM_RING = 17.3 * BELL_S             # u from the axis where the arms leave the manubrium's end
ARM_TILT = [14.0, 10.0, 6.0, 3.0]
ARM_SPIN = 24.0             # degrees an arm winds round the axis with each reach: the curtains spiral (chosen)
ROUND16 = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
ROUND8 = [0, 4, 2, 6, 1, 5, 3, 7]
ROUND4 = [0, 2, 1, 3]


def _order():
    """Every member but the crown, in the order it withers (first to go first)."""
    o = [f"t{n}_3" for n in ROUND16]                                  # 100 -> 84: the curtain shortens from its tips
    o += [f"a{k}_4" for k in ROUND4]                                  # -> 80
    o += [f"t{n}_2" for n in ROUND16]                                 # -> 64
    o += [f"a{k}_3" for k in ROUND4]                                  # -> 60
    o += [f"l{2 * j + 1}" for j in ROUND8]                            # -> 52: every other lobe
    o += ["m3"]                                                       # -> 51
    o += [f"a{k}_2" for k in ROUND4]                                  # -> 47
    o += [f"l{2 * j}" for j in ROUND8]                                # -> 39: the other lobes
    o += ["m2"]                                                       # -> 38
    o += [f"t{n}_1" for n in [1, 9, 5, 13, 3, 11, 7, 15]]             # -> 30: the tentacles at the facets' middles
    o += [f"t{n}_1" for n in [0, 8, 4, 12, 2, 10, 6, 14]]             # -> 22
    o += [f"a{k}_1" for k in ROUND4]                                  # -> 18
    o += ["m1"]                                                       # -> 17
    o += [f"w{j}" for j in ROUND8]                                    # -> 9: the walls
    o += [f"v{j}" for j in ROUND8]                                    # -> 1: the vault; the crown is the last
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99

# How it moves (science). A medusa swims by bell pulses: the ring (coronal) muscle under the bell squeezes it, the
# lappets fold in and water is driven out behind; the elastic jelly springs the bell open again (rowing, for a wide
# flat bell, jetting for a tall one). Villanueva and Priya (2014) measured Cyanea capillata in situ: a cycle of 5.4 s,
# 0.19 Hz, contraction about 2 s of it (0.37 of the cycle), the margin turning the most. A colossus beats slower:
# 0.12 Hz (chosen), squeeze share 0.37 (from Cyanea). Our numbers (chosen, not measured): the crown squeezes to 0.92
# of its width; the vault panels fold in about their top edge by 0.05 rad, the walls by 0.09 rad a twentieth of a
# cycle later, the lobes by 0.3 rad a tenth later (the rim moves the most); the manubrium and the arms follow, each
# reach of an arm a little later; a wave runs down every tentacle, each reach's crystal riding the tail of the one
# before (solved joint by joint), the root reach riding the wall's foot as it folds.
MOTION = {"kind": "pulse", "frequency_hz": 0.12, "squeeze_share": 0.37,
          "bell": {"crown_sq": [1.0, 0.92], "vault_fold_rad": 0.05, "wall_fold_rad": 0.09, "lobe_fold_rad": 0.3,
                   "fold_peak": 0.37, "wall_lag": 0.05, "lobe_lag": 0.1,
                   "formula": "each panel and lobe turns in about its own tangent through its crystal (its top edge) by fold cos(2 pi x): the vault a little, the wall more, the lobes the most, each later"},
          "arms": {"tilts": [0.05, 0.07, 0.09, 0.11], "lag_cycles": 0.2},
          "tentacles": {"tilts": [0.04, 0.07, 0.1], "lag_cycles": 0.25,
                        "formula": "reach i turns about its tentacle's hinge by tilts[i] cos(2 pi x_i); its crystal rides the tail of the reach before (a and lag solved joint by joint), and the root reach rides the wall's foot"},
          "source": "Villanueva and Priya 2014, Cyanea capillata bell kinematics analysis through corrected in situ imaging and modeling using strategic discretization techniques, PLoS ONE 9(12): e115220"}

COLONY = {"name": "Cathedral Medusa", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "lionsmane",
          "premise": "A colossal jellyfish longer than three cells: a vaulted bell like a cathedral's dome, a rim of lobes that folds in at every beat, four frilled oral arms and a curtain of sixteen very long stinging tentacles.",
          "science": "A scyphozoan medusa at the largest scale: a domed bell of radial canals, a lappeted margin, a manubrium and four oral arms, marginal tentacles between the lappets; it swims by bell pulses, 0.37 of each cycle a squeeze (Villanueva and Priya 2014).",
          "motion": MOTION}


def _v(*a):
    return [round(x, 4) for x in a]


def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


def _local(st, pt):
    """A point of a station's member (its own frame, scale 1) in the colony's frame."""
    m = CO.quat_matrix(st["q"])
    return [st["p"][i] + sum(m[i][j] * pt[j] for j in range(3)) * st["s"] for i in range(3)]


def _panel(pid, part, deg, top, foot, u):
    a = math.radians(deg)
    rad, tan = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
    down = _unit([rad[0] * (foot[0] - top[0]), rad[1] * (foot[0] - top[0]), foot[1] - top[1]])
    p = [rad[0] * top[0], rad[1] * top[0], top[1]]
    return {"id": pid, "part": part, "role": "body", "p": [round(v, 2) for v in p], "q": CO.quat_facing([-c for c in down], tan),
            "s": round(BELL_S, 4), "chain": "bell", "u": u}


_ROOTS = {}


def _all():
    """Every station of the full colony (100), placed by its place alone, so a survivor never moves."""
    out = {"crown": {"id": "crown", "part": "great_medusa_crown", "role": "head", "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0],
                     "s": round(BELL_S, 4), "chain": "bell", "u": 0.0}}
    walls = {}
    for j, deg in enumerate(PANEL_AT):
        out[f"v{j}"] = _panel(f"v{j}", "great_medusa_vault", deg, CAP, VAULT, 0.33)
        walls[j] = out[f"w{j}"] = _panel(f"w{j}", "great_medusa_wall", deg, VAULT, WALL, 0.66)
    # lobes: two under each wall panel, at the middles of its hem's scallops
    for j, deg in enumerate(PANEL_AT):
        for m, x in ((0, -LOBE_X), (1, LOBE_X)):
            at = _local(walls[j], (x, 0.0, LOBE_Z))
            r = math.hypot(at[0], at[1])
            rad = (at[0] / r, at[1] / r, 0.0)
            tan = (-rad[1], rad[0], 0.0)
            t = math.radians(LOBE_FLARE)
            down = (rad[0] * math.sin(t), rad[1] * math.sin(t), -math.cos(t))
            lid = f"l{2 * j + m}"
            out[lid] = {"id": lid, "part": "great_medusa_lobe", "role": "body", "p": [round(v, 2) for v in at],
                        "q": CO.quat_facing([-c for c in down], tan), "s": round(BELL_S, 4), "chain": "rim", "u": 1.0}
    # the manubrium on the axis under the crown, and the arms from its end (placed from the full stalk, so they stay)
    stalk = CO.chain([(f"m{i}", "great_medusa_stalk", "body", round(STALK_S, 4)) for i in (1, 2, 3)], start=(0.0, 0.0, -7.2 * BELL_S),
                     name="manubrium", first_at_start=False)
    for st in stalk:
        out[st["id"]] = st
    end_z = CO.tail_point(stalk[-1])[2]
    for k, deg in enumerate(ARM_AT):
        def back(i, deg=deg):
            a = math.radians(deg + ARM_SPIN * i)
            t = math.radians(ARM_TILT[min(i, len(ARM_TILT) - 1)])
            return (math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), -math.cos(t))
        a = math.radians(deg)
        rad = (math.cos(a), math.sin(a), 0.0)
        items = [(f"a{k}_{i}", "great_medusa_armtip" if i == ARM_REACHES else "great_medusa_arm", "tail" if i == ARM_REACHES else "limb",
                  round(ARM_S * ARM_TAPER ** (i - 1), 4))
                 for i in range(1, ARM_REACHES + 1)]
        for st in CO.chain(items, start=(rad[0] * ARM_RING, rad[1] * ARM_RING, end_z), back=back, side=rad, name=f"arm{k}", first_at_start=False):
            out[st["id"]] = st
    # tentacles: one at every notch between two lobes (the panels' corners and the hems' middles), inside the rim
    for n in range(TENTACLES):
        deg = 22.5 * n
        corner = n % 2 == 0
        r = (WALL[0] / COS8 if corner else WALL[0]) - TENT_IN
        a = math.radians(deg)
        out_dir = (math.cos(a), math.sin(a), 0.0)
        start = (out_dir[0] * r, out_dir[1] * r, WALL[1] - 1.6 * BELL_S)
        _ROOTS[n] = start

        def back(i, deg=deg):
            o = math.radians(deg + TENT_SPIN * i)
            t = math.radians(TENT_TILT[min(i, len(TENT_TILT) - 1)])
            return (math.cos(o) * math.sin(t), math.sin(o) * math.sin(t), -math.cos(t))
        items = [(f"t{n}_{i}", "great_medusa_tent", "tail" if i == REACHES else "limb", round(TENT_S, 4)) for i in range(1, REACHES + 1)]
        for st in CO.chain(items, start=start, back=back, side=out_dir, name=f"tent{n}", first_at_start=False):
            out[st["id"]] = st
    return out


_ALL = _all()
assert len(_ALL) == 100 and set(_ALL) == set(ORDER) | {"crown"}


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("crown")
    return [dict(_ALL[k]) for k in _ALL if k in have]


def _foot_sway(st_wall, foot):
    """How the point `foot` (colony frame) on a wall panel moves as the panel folds: the amplitude vector of
    tilt cos(2 pi (f t - lag)) about the panel's tangent through its crystal (small-angle)."""
    m = CO.quat_matrix(st_wall["q"])
    h = (m[0][0], m[1][0], m[2][0])
    r = [foot[i] - st_wall["p"][i] for i in range(3)]
    return [MOTION["bell"]["wall_fold_rad"] * v for v in CO._cross(h, r)]


def motion(c, sts):
    """Each station's share of the pulse (colony.MOTION_FORMULA). The panels and lobes fold in about their top edges
    (each a later share of the cycle, the squeeze's deepest at about 0.37 of it); the crown narrows; each tentacle's
    root reach rides the wall's foot it hangs from, and every next reach rides the tail of the one before."""
    M, out, chains = MOTION, {}, {}
    B = M["bell"]
    for st in sts:
        sid = st["id"]
        m = CO.quat_matrix(st["q"])
        tangent = (m[0][0], m[1][0], m[2][0])          # a panel's or lobe's own x: the bell's girth there
        if sid == "crown":
            out[sid] = {"sq": tuple(B["crown_sq"]), "lag": 0.0}
        elif st["part"] == "great_medusa_vault":
            out[sid] = {"tilt": B["vault_fold_rad"], "hinge": tangent, "lag": B["fold_peak"]}
        elif st["part"] == "great_medusa_wall":
            out[sid] = {"tilt": B["wall_fold_rad"], "hinge": tangent, "lag": B["fold_peak"] + B["wall_lag"]}
        elif st["part"] == "great_medusa_lobe":
            # its crystal rides the wall's foot (heave: the wall's fold, a quarter cycle on), and it folds in on its own beat
            wall = _ALL[f"w{int(sid[1:]) // 2}"]
            out[sid] = {"a": tuple(_foot_sway(wall, st["p"])), "lag": B["fold_peak"] + B["wall_lag"] - 0.25,
                        "tilt": B["lobe_fold_rad"], "hinge": tangent, "tilt_lag": B["fold_peak"] + B["lobe_lag"]}
        elif st["chain"].startswith(("arm", "tent")):
            chains.setdefault(st["chain"], []).append(st)
    for name, ch in chains.items():
        ch.sort(key=lambda s: int(s["id"].split("_")[1]))
        tent = name.startswith("tent")
        spec = M["tentacles"] if tent else M["arms"]
        m0 = CO.quat_matrix(ch[0]["q"])
        across, hinge = (m0[0][0], m0[1][0], m0[2][0]), (m0[0][1], m0[1][1], m0[2][1])
        a, lag, root = 0.0, spec["lag_cycles"], None
        if tent:
            # the root reach rides the foot of the wall (or the two walls, at a corner) it hangs from, whether or not
            # that wall is still there (a survivor keeps its motion)
            n = int(name[4:])
            deg = 22.5 * n
            walls = [j for j, at in enumerate(PANEL_AT) if abs((at - deg + 180.0) % 360.0 - 180.0) < 23.0]
            foot = _ROOTS[n]
            root = [sum(_foot_sway(_ALL[f"w{j}"], foot)[i] for j in walls) / len(walls) for i in range(3)]
            a = sum(root[i] * across[i] for i in range(3))
            lag = B["fold_peak"] + B["wall_lag"] - 0.25
        for i, st in enumerate(ch):
            idx = int(st["id"].split("_")[1])
            if idx > 1:
                prev = ch[i - 1]
                pt = spec["tilts"][int(prev["id"].split("_")[1]) - 1]
                b = pt * CO.load_part(prev["part"])["rear"] * prev["s"]
                amp, delta = math.hypot(a, b), math.atan2(b, a)
                a, lag = amp, lag + delta / (2 * math.pi)
                vec = tuple(v * a for v in across)
            else:
                vec = tuple(root) if root else tuple(v * a for v in across)
            out[st["id"]] = {"a": vec, "lag": round(lag, 4), "tilt": spec["tilts"][idx - 1], "hinge": hinge}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Space", "Jade")       # its largest element share and its largest domain share
RECIPE = [
    ({"part": "great_medusa_crown"}, "Space", "Jade"),   # the summit of the vault: the space it encloses
    ({"part": "great_medusa_vault"}, "Space", "Jade"),   # the dome
    ({"part": "great_medusa_wall"}, "Mass", "Jade"),     # the bell's thick wall
    ({"part": "great_medusa_lobe"}, "Time", "Gold"),     # the lobes keep the beat
    ({"part": "great_medusa_stalk"}, "Mass", "Blue"),    # the manubrium
    ({"part": "great_medusa_arm"}, "Charge", "Ruby"),    # the oral arms take the prey
    ({"part": "great_medusa_armtip"}, "Charge", "Ruby"),
    ({"id": r"^t\d+_1$"}, "Space", "Jade"),              # the tentacle curtain spans the water
    ({"id": r"^t\d+_2$"}, "Space", "Blue"),
    ({"id": r"^t\d+_3$"}, "Charge", "Jade"),             # the stinging tips
]
