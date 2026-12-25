"""Lantern Maw (Giant: 20 to 30 crystals): a deep-sea anglerfish of the HyperSea. A huge round globe that is mostly
gaping maw, ringed with long needle fangs; a great fishing rod arching from the brow forward over the maw to hang a
glowing lamp in front of the teeth; a short tapering body, a soft fin above and below, small paddles and a rounded tail.

THE REAL ANIMAL (Melanocetus johnsonii and kin, Ceratioidei): a child draws a ball that is all mouth, needle teeth,
and a rod with a light on the end. The rod (illicium) is the first dorsal spine moved onto the snout; the lamp (esca)
holds luminous symbiotic bacteria; the fish hangs nearly still in the dark, works the lure and engulfs whatever comes
to the light, its jaws gaping wider than a right angle and its teeth folding inward to let prey in and not out
(Pietsch 2009, Oceanic Anglerfishes: Extraordinary Diversity in the Deep Sea, University of California Press; from
memory, not looked up).
THE HYPERSEA'S: the whole icon lies in ONE plane (the side view): the round globe with its wedge of a maw, the fangs
(each turned so its blade shows in profile), the rod's arch, the lamp, the soft fins and the tail fan. Only the
paddles stand across it. Exaggerated where it counts: the maw is 82 degrees and the rod is longer than the body,
an arch that rises a body's depth over the brow (deliberately bonkers; Gigantactis comes nearest). From ahead it is an
oval maw ringed with fangs pointing in. The Etherion of the globe burns in the throat; the lamp's crystal is its light.

WHAT WITHERS (outside in, the nouns last): the rod's outer reaches and the side fangs first, the lamp sliding back
along the arch as each reach goes; then the stock and its soft fins, the paddles, the trunk; the front fangs last of
the teeth, the tail fan (it holds the sting) after them, then the rod's root, the lamp, and at 1 the globe alone, the
maw. At 11 crystals it is the globe, three fangs, a rod of three reaches with its lamp, the trunk and the tail fan:
still the anglerfish. At 10 it hands over to the Moon Mola, its closest relative on the Big tier: anglerfishes and
the pufferfish order (the ocean sunfish's) are sister groups in the molecular trees (Miya et al. 2003, Mol.
Phylogenet. Evol. 26:121; from memory, not looked up).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

G = CO._module(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parts", "abyss_angler_globe.py"), "abyss_angler_globe_geom")

SG = 4.0                                   # the globe's scale: the maw is the noun
SCALE = {"trunk": 3.6, "stock": 3.3, "fan": 3.0, "paddle": 2.4, "lamp": 3.4}
ROD_S = [round(1.6 - 0.04 * i, 3) for i in range(10)]                    # each rod reach's scale, by its place: tapering out to the lamp
ROD_T0, ROD_DT = math.radians(-12.0), math.radians(20.0)                    # the arch: the root reach leans 8 degrees forward of straight up, each next turns 15 more
LAMP_TURN = math.radians(90.0)                                            # the lamp hangs this far on from the rod's last reach (straight down at most)
BROW = (0.0, 0.0, -12.0)                                                   # where the rod roots on the globe's crown: (x, y set below, z at scale 1)
PADDLE_Z = -45.0                                                          # the paddles' crystal, behind the globe on the axis (at the globe's scale)
# the fangs: (id, angle round the maw in degrees, scale, rake back): long at the front, short at the corners; the
# lower jaw's front fangs longest (as in Melanocetus), the upper raked back further so the two rows cross in profile
FANGS = {"fl0": (270.0, 4.4, 0.1), "fu1": (124.0, 3.1, 0.36), "fu2": (56.0, 3.1, 0.36), "fl1": (304.0, 3.2, 0.14), "fl2": (236.0, 3.2, 0.14),
         "fu0": (90.0, 4.0, 0.34), "fu3": (146.0, 2.3, 0.4), "fu4": (34.0, 2.3, 0.4), "fl3": (326.0, 2.4, 0.18), "fl4": (214.0, 2.4, 0.18),
         "fu5": (162.0, 1.4, 0.44), "fu6": (18.0, 1.4, 0.44), "fl5": (342.0, 1.45, 0.22), "fl6": (198.0, 1.45, 0.22)}

# How it moves (science where cited; numbers chosen). A ceratioid female hangs nearly motionless, holding station by
# sculling its pectorals, and swims slowly with tail beats when it moves at all; the lure is swung by muscles at the
# rod's base (Pietsch 2009; from memory). Chosen: 0.4 Hz; the rod swings as one rigid arch about its root by 7
# degrees each way (the jig); the body beats a slow wave across the icon plane, nothing at the globe and growing to
# 0.07 L at the tail fan (u^2, wavelength 0.9 L); the globe breathes (squeezed to 0.97 across).
MOTION = {"kind": "hang-and-jig", "squeeze_share": 0.4, "frequency_hz": 0.4, "rod_swing_deg": 7.0, "amplitude_tail": 0.07,
          "amplitude_pow": 2.0, "wavelength": 0.9, "plane": "the body beats across the icon plane (colony x); the rod swings in it",
          "formula": "rod reach: a = swing x (p - root) (a rigid turn about the root, tilt in step, tilt_lag 0.25); body: x(u, t) = "
                     "amplitude_tail L u^2 sin(2 pi (u / wavelength - f t)), u = share along the spine from the maw",
          "source": "Pietsch 2009, Oceanic Anglerfishes (hovering ambush, lure worked by the rod's base; from memory); numbers chosen"}

COLONY = {"name": "Lantern Maw", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "sunfish",
          "premise": "A deep-sea anglerfish of the HyperSea: a huge round maw ringed with needle fangs, a great rod arching over it to hang a glowing lamp before the teeth.",
          "science": "Ceratioid anglerfish: illicium and bacterial esca, gape wider than a right angle, depressible needle teeth, hovering ambush (Pietsch 2009); sister to the pufferfish order (Miya et al. 2003).",
          "motion": MOTION}

ORDER = ["globe", "lamp", "rod0", "fan", "fl0", "rod1", "fu1", "fu2", "trunk", "rod2", "fu0", "fl1", "fl2", "rod3", "paddle",
         "stock", "rod4", "fu3", "fu4", "rod5", "fl3", "fl4", "rod6", "fu5", "fu6", "rod7", "fl5", "fl6", "rod8", "rod9"]   # the c-th id joins at c crystals
FACE = CO.quat_facing((0.0, 0.0, 1.0), (1.0, 0.0, 0.0))


def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


def _fang(fid):
    a_deg, s, rake = FANGS[fid]
    a = math.radians(a_deg)
    root = [v * SG for v in G.rim(a)]
    up = 1.0 if math.sin(a) > 0 else -1.0
    inward = _unit([-0.3 * math.cos(a), -up, -rake])                      # across the maw toward the other jaw, a little in, raked back
    side = [1.0, 0.0, 0.0]                                                # the blade lies flat in the icon plane: full length in profile
    return {"id": fid, "part": "abyss_angler_fang", "role": "head", "p": [round(v, 2) for v in root],
            "q": CO.quat_facing([-c for c in inward], side), "s": s, "chain": "maw", "u": 0.0}


def _rod(have):
    n = sum(1 for i in range(10) if f"rod{i}" in have)
    y = G.major(BROW[2]) * SG - 4.0
    start = (0.0, y, BROW[2] * SG)
    def ang(i):
        if i < n:
            return ROD_T0 + ROD_DT * i
        return min(ROD_T0 + ROD_DT * (n - 1) + LAMP_TURN, math.pi)        # the lamp hangs: turned on past the rod's tip, never past straight down
    way = lambda i: (0.0, math.cos(ang(i)), math.sin(ang(i)))
    items = [(f"rod{i}", "abyss_angler_rod", "body", ROD_S[i]) for i in range(n)]
    if "lamp" in have:
        items.append(("lamp", "abyss_angler_lamp", "head", SCALE["lamp"]))
    if not items:
        return []
    return CO.chain(items, start=start, back=way, side=(1.0, 0.0, 0.0), name="rod", first_at_start=n > 0)


def layout(c):
    have = set(ORDER[:c])
    spine = [("globe", "abyss_angler_globe", "head", SG)]
    for mid in ("trunk", "stock", "fan"):
        if mid in have:
            spine.append((mid, f"abyss_angler_{mid}", "tail" if mid == "fan" else "body", SCALE[mid]))
    out = CO.chain(spine, lap=0.0, name="spine")
    if "paddle" in have:
        out.append({"id": "paddle", "part": "abyss_angler_paddle", "role": "body", "p": [0.0, 0.0, round(PADDLE_Z * SG, 2)], "q": FACE,
                    "s": SCALE["paddle"], "chain": "paddle", "u": 0.0})
    out += [_fang(f) for f in FANGS if f in have]
    out += _rod(have)
    return out


def motion(c, sts):
    spine = [s for s in sts if s["chain"] == "spine"]
    front = spine[0]["p"][2] + CO.load_part(spine[0]["part"])["front"] * spine[0]["s"]
    L = max(1.0, front - CO.tail_point(spine[-1])[2])
    sw = math.radians(MOTION["rod_swing_deg"])
    root = None
    out = {}
    rods = [s for s in sts if s["chain"] == "rod"]
    if rods:
        root = rods[0]["p"] if rods[0]["id"].startswith("rod") else None
    for st in sts:
        if st["chain"] == "spine" or st["chain"] == "paddle":
            part = CO.load_part(st["part"])
            u = min(1.0, max(0.0, (front - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L))
            amp = MOTION["amplitude_tail"] * L * u ** MOTION["amplitude_pow"]
            slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)
            m = {"a": (amp, 0.0, 0.0), "lag": u / MOTION["wavelength"], "tilt": math.atan(slope), "hinge": (0.0, 1.0, 0.0)}
            if st["id"] == "globe":
                m["sq"] = (1.0, 0.97)
            out[st["id"]] = m
        elif st["chain"] == "rod" and root is not None:
            r = [st["p"][i] - root[i] for i in range(3)]
            out[st["id"]] = {"a": (0.0, -sw * r[2], sw * r[1]), "lag": 0.0, "tilt": sw, "tilt_lag": 0.25, "hinge": (1.0, 0.0, 0.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Charge", "Gold")
RECIPE = [
    ({"part": "abyss_angler_fang"}, "Charge", "Gold"),     # the fangs: the bite, Charge; Gold, the hunter's crown
    ({"part": "abyss_angler_lamp"}, "Charge", "Gold"),     # the lamp: living light that draws prey in, Charge (bioluminescence, true science)
    ({"part": "abyss_angler_globe"}, "Charge", "Gold"),    # the maw that engulfs
    ({"id": "rod[0-4]$"}, "Charge", "Gold"),               # the rod's root reaches, worked by its muscles
    ({"part": "abyss_angler_rod"}, "Space", "Blue"),       # the rod's outer reaches: reach out into the dark, Space
    ({"part": "abyss_angler_trunk"}, "Mass", "Jade"),      # the short heavy body
    ({"part": "abyss_angler_stock"}, "Time", "Ruby"),      # the stock and its soft fins keep the slow beat: Time
    ({"part": "abyss_angler_paddle"}, "Time", "Ruby"),     # the paddles that hold it still in the dark
    ({"part": "abyss_angler_fan"}, "Time", "Ruby"),        # the tail fan and the sting
]
