"""Comet Skimmer (Big: 3 to 10 crystals): a flying fish of the HyperSea: a slim torpedo with two vast fin-wings held
flat like a glider's, a small second pair behind them, and a forked tail whose one lobe runs on twice as long.

THE REAL ANIMAL (Exocoetidae): a child draws a little fish with two huge wings held straight out and a forked tail.
The pectoral fins are fans of fin rays as long as the body is, held rigid and flat in the glide; the four-winged kinds
(Cypselurus, Cheilopogon) add enlarged pelvics behind them; the tail is hypocercal, its lower lobe the longer, and it
sculls 50 to 70 beats a second at the surface to taxi to take-off speed, then the fish glides 50 m and more (Davenport
1994, Rev. Fish Biol. Fish. 4:184; Park and Choi 2010, J. Exp. Biol. 213:3269; figures from memory, not looked up).
THE HYPERSEA'S: everything lies in ONE plane, the icon plane (the colony's x-z): the fin-wings, the pelvic fans, the
fork and the head's great orbs, so the view from above is the whole glider. Each fin-wing is a FAN of three rayed
sectors from one root beside the body (a broad leading one, parts/flying_fish_wing.py, and two slimmer, parts/flying_fish_fan.py), the leading longest, each far edge an arc, so
the spread fin is the real fan of rays with its rounded, scalloped trailing edge. The fork is equal in the body member
(a member is the same N times round its axis) and the colony lays a slim blade (parts/flying_fish_lobe.py) along ONE
lobe, so the colony's fork is lopsided as the real one is. EXAGGERATED (Garrett: "in just the right places"): the span
is about one and a half times the length of the fish to the fork; the orbs stand proud of the head; the long lobe is
about twice the short. DELIBERATELY BONKERS: the stings at the fork's tips (a flying fish has none).

WHAT WITHERS (ORDER: the c-th id joins at c crystals; the last joined withers first): the trailing wing sectors first
(the fan narrows to its leading blade), then the pelvic fans, then the leading wings' middle sectors, then the long
lobe, then the head; the leading sectors (the swept blades of the wings) are the last thing the body loses. So at 3
crystals it is the torpedo, its fork with the stings and two swept wing blades: still a fish with wings; at 2 a fish
with one wing; at 1 the forked torpedo, which becomes the 8-prism Flyingfish rung body.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

BODY_S = 3.4                    # the torpedo's scale (chosen)
HEAD_S = 3.3                    # the head's scale: as wide as the torpedo, its orbs proud of it
HEAD_AT = 21.0                  # the head's crystal this far ahead of the body's (a heart and its clearance at scale 3.3 is 20.1)
ROOT = (12.0, -24.0)            # each fin-wing's fan root: out from the axis, along it (colony units; behind the head)
D_W, R_W = 18.0, 100.0          # parts/flying_fish_wing.py: a sector starts D out from the root and ends on the arc R
LEAD = 10.0                     # the fan's leading edge, degrees swept back from straight out (chosen)
SECTORS = [("wa", "flying_fish_wing", 14.0, 2.7), ("wb", "flying_fish_fan", 9.0, 2.4), ("wc", "flying_fish_fan", 9.0, 1.8)]
                                # leading to trailing: (key, part, its half-angle, scale); the leading rays longest, as in the fish
PELVIC = (-172.0, 2.1)          # the pelvic fans' crystal on the axis (z) and scale: behind the wings' trailing sector
LOBE_ON = (1, 0.55, 2.4)
LOBE_IN = 0.0                   # degrees the long lobe turns in toward the axis from its fork lobe's line (0: it runs straight on; 8 crossed its own lobe)
DIHEDRAL = 9.0                  # degrees each fin-wing rises out of the icon plane: a glider's shallow V from ahead (chosen)
ORDER = ["body", "war", "wal", "head", "lobe", "wbr", "wbl", "pelvic", "wcr", "wcl"]


def _dir(ang, sign):
    a = math.radians(ang)
    return [sign * math.cos(a), 0.0, -math.sin(a)]


def _lift(v, sign):
    """A vector of a flat wing, turned about the travel axis so the wing rises outward by DIHEDRAL."""
    c, s = math.cos(math.radians(DIHEDRAL)), math.sin(math.radians(DIHEDRAL)) * sign
    return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]]


def _sector(i, sign):
    key, part, half, s = SECTORS[i]
    ang = LEAD + sum(2 * h for _, _, h, _ in SECTORS[:i]) + half
    d0 = _dir(ang, sign)
    d, side = _lift(d0, sign), _lift([-d0[2] * sign, 0.0, d0[0] * sign], sign)
    root = [sign * ROOT[0], 0.0, ROOT[1]]
    return {"id": key + ("r" if sign > 0 else "l"), "part": part, "role": "limb",
            "p": [round(root[c] + d[c] * D_W * s, 2) for c in range(3)], "q": CO.quat_facing([-v for v in d], side),
            "s": s, "chain": "wing" + ("r" if sign > 0 else "l"), "u": round(i / 2, 4)}


def _full():
    out = [{"id": "body", "part": "flying_fish_body", "role": "body", "p": [0.0, 0.0, 0.0], "q": CO.quat_facing((0.0, 0.0, 1.0)),
            "s": BODY_S, "chain": "spine", "u": 0.5},
           {"id": "head", "part": "flying_fish_head", "role": "head", "p": [0.0, 0.0, HEAD_AT], "q": CO.quat_facing((0.0, 0.0, -1.0)),
            "s": HEAD_S, "chain": "spine", "u": 0.0}]
    for sign in (1, -1):
        for i in range(len(SECTORS)):
            out.append(_sector(i, sign))
    out.append({"id": "pelvic", "part": "flying_fish_pelvic", "role": "limb", "p": [0.0, 0.0, PELVIC[0]], "q": CO.quat_facing((0.0, 0.0, 1.0)),
                "s": PELVIC[1], "chain": "spine", "u": 0.7})
    # the long lobe: laid along the body's lobe on one side, from LOBE_ON's share of it on past its tip
    sign, share, s = LOBE_ON
    lobe = [(0.8, -56.0), (7.0, -64.0), (14.0, -74.0), (21.0, -87.0), (27.0, -102.0)]      # parts/flying_fish_body.py Lobe
    seg = min(int(share * (len(lobe) - 1)), len(lobe) - 2)
    f = share * (len(lobe) - 1) - seg
    (x0, z0), (x1, z1) = lobe[seg], lobe[seg + 1]
    at = [sign * BODY_S * (x0 + (x1 - x0) * f), 0.0, BODY_S * (z0 + (z1 - z0) * f)]
    tx, tz = lobe[-1][0] - lobe[-2][0], lobe[-1][1] - lobe[-2][1]
    n = math.hypot(tx, tz)
    ci, si = math.cos(math.radians(LOBE_IN)), math.sin(math.radians(LOBE_IN))
    d = [sign * (tx * ci + tz * si) / n, 0.0, (tz * ci - tx * si) / n]
    out.append({"id": "lobe", "part": "flying_fish_lobe", "role": "tail", "p": [round(v, 2) for v in at], "q": CO.quat_facing([-v for v in d], (1.0, 0.0, 0.0)),
                "s": s, "chain": "tail", "u": 1.0})
    return out


FULL = _full()
BY_ID = {st["id"]: st for st in FULL}
assert set(ORDER) == set(BY_ID) and len(ORDER) == len(BY_ID), sorted(set(ORDER) ^ set(BY_ID))

# How it moves (science, numbers marked). A flying fish in the air does not flap: the fins are held rigid as a fixed
# wing and only tremble, while the tail's lower lobe sculls at 50 to 70 Hz to taxi (Davenport 1994; from memory, not
# looked up). In the HyperSea it glides: the torpedo sculls its fork across the icon plane (the body member's own sway
# at 1.4 Hz, chosen: the real beat slowed so it can be seen), and the colony's stations take a slow trim rock of the
# glide at 0.35 Hz (chosen): each fin-wing turns as one rigid flap about a hinge line through its root parallel to the
# travel axis (tilt_lag = lag + 0.25, so a crystal heaves by exactly what the turn moves it and the fan stays one
# surface), both wings rising together by a small 0.07 rad (chosen: a glider's trim, not a beat); the pelvic fans trim
# against them. The long lobe takes no station motion: it sculls by its own limbs' sway at the body's 1.4 Hz, as the
# fork does (a station heave at the colony's 0.35 Hz could not ride a fork beating at 1.4 Hz: it opened a 14 u gap).
MOTION = {"kind": "glide", "frequency_hz": 0.35, "squeeze_share": 0.5,
          "wings": {"flap_rad": 0.07, "formula": "every wing sector: tilt flap_rad about (0, 0, side) with tilt_lag = lag + 0.25; heave "
                                                 "a = flap_rad (hinge x (p - root)): a rigid trim about the fan's root line"},
          "pelvic_rad": -0.05, "scull_hz": 1.4,
          "source": "Davenport 1994, Rev. Fish Biol. Fish. 4:184 (rigid gliding fins, sculling lower lobe); Park and Choi 2010, "
                    "J. Exp. Biol. 213:3269 (the wing as a glider, pelvic trim); from memory, not looked up; 0.35 Hz, flap_rad, "
                    "pelvic_rad and the 1.4 Hz scull chosen"}

COLONY = {"name": "Comet Skimmer", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "flyingfish",
          "premise": "A flying fish of many crystals: a slim torpedo gliding on two vast fans of fin-wing held flat, a small "
                     "second pair behind, and a forked tail whose long lobe trails like a comet's.",
          "science": "Rigid gliding pectoral fins of fanned rays, enlarged pelvics for trim, and a hypocercal tail whose long lower "
                     "lobe sculls to take-off (Davenport 1994; Park and Choi 2010; from memory, not looked up).",
          "motion": MOTION}


def layout(c):
    have = set(ORDER[:c])
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in FULL if st["id"] in have]


def motion(c, sts):
    out, w = {}, MOTION["wings"]
    for st in sts:
        if st["chain"].startswith("wing"):
            sg = 1 if st["id"].endswith("r") else -1
            h = [0.0, 0.0, float(sg)]
            off = [st["p"][0] - sg * ROOT[0], st["p"][1], st["p"][2] - ROOT[1]]
            mv = CO._cross(h, off)
            out[st["id"]] = {"a": tuple(w["flap_rad"] * v for v in mv), "lag": 0.0, "tilt": w["flap_rad"], "tilt_lag": 0.25, "hinge": h}
        elif st["id"] == "pelvic":
            out[st["id"]] = {"a": (0.0, 0.0, 0.0), "lag": 0.0, "tilt": MOTION["pelvic_rad"], "tilt_lag": 0.25, "hinge": (0.0, 0.0, 1.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Space", "Gold")
RECIPE = [
    ({"id": "w[ab][rl]"}, "Space", "Gold"),              # the great fin-wings' leading and middle sectors: Space, reach; Gold, sunlit glide
    ({"part": "flying_fish_fan"}, "Space", "Blue"),      # the trailing sectors
    ({"part": "flying_fish_pelvic"}, "Space", "Gold"),   # the second wings
    ({"part": "flying_fish_head"}, "Charge", "Gold"),    # the orbs that see through two worlds
    ({"part": "flying_fish_lobe"}, "Time", "Ruby"),      # the sculling lobe: the beat
    ({"part": "flying_fish_body"}, "Time", "Jade"),      # the torpedo and its fork: the beat
]
