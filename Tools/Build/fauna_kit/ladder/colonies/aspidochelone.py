"""Aspidochelone (Kaiju: 50 to 100 crystals): the world turtle of legend: a sea turtle whose shell carries a range of
mountains, so vast that it is an island: a beaked head, four great paddle flippers, a domed shell of scutes, peaks.

THE REAL ANIMAL: a sea turtle (Chelonia, Caretta, Dermochelys): a shell of fused bone under horny scutes, wider than
high; a short neck and a toothless hooked beak; front flippers long, stiff, pointed hydrofoils (a leatherback's span
nearly twice its carapace), hind flippers short rudders; a stub of tail (from memory, not looked up).
THE LEGEND: the aspidochelone of the Physiologus and the medieval bestiaries, a sea beast so large that sailors took
it for an island, landed and lit a fire, and were drowned when it dived.
DELIBERATELY BONKERS: its island is a mountain range: thirteen spires of rock stand on the shell, the tallest higher
than the shell is long, each closing to a needle summit (the colony's stings); the front flippers are exaggerated
to a scythe span about three times the shell's width; the beak is half again as long as the skull is wide.
THE HYPERSEA'S: one member a crystal, 100 at its top: the beak, two neck crags, nine shell bands (widest in the
middle: an oval from above), a tail crag and its point, two front flippers of five paddles and a tip, two hind
flippers of two paddles and a tip, and 68 members of mountain in thirteen spires (crags, each 0.78 the one below,
and a summit). Child shapes: the domed shell with the mountains (spires), the four paddles (flipper chains), the
hooked beak on its neck (beak + neck crags).

WHAT WITHERS: first the tail, then a reach from behind each flipper's tip, then the mountains shorten (a crag goes
from under a summit, so every spire keeps its point), the spires toward set counts (AT50) so the range keeps its
profile and the small ridges go first; by 50 it is a turtle with a lower range (three great peaks and their ridges);
then the front flippers lose a reach, the hind flippers are down to their tips, the last shell band goes, and the
range comes down to its four greatest peaks: at 31 a turtle with beak, neck, eight shell bands, three-reach front
flippers, hind tips and a four-peaked range. Below that the mountains go, then the flippers, the shell from behind,
the neck; the beak is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
SCUTE = CO.load_part("aspidochelone_scute")
TOP, SIDE = 60.0, 100.0                        # the scute's half-height and half-width at scale 1 (parts/aspidochelone_scute.py)
BEAK, NECK = 4.6, [2.6, 3.0]                  # scales over K
SHELL = [1.35, 2.3, 2.95, 3.25, 3.35, 3.25, 2.95, 2.3, 1.3]   # the bands, nose to tail: an oval from above, a lens from the side
TAIL = [2.0, 2.3]                              # the tail crag and its point
FRONT_ROOT, FRONT_N, FRONT_TAPER = 3.2, 5, 0.82            # paddles, then a tip
HIND_ROOT, HIND_N, HIND_TAPER = 1.7, 2, 0.82
DROOP = 0.22                                   # the flippers hang a little below the shell's plane at rest (chosen)
SPIRE_TAPER = 0.78                             # each crag 0.78 the one below (parts/aspidochelone_crag.py narrows by that)
# the range: (name, x as a share of the shell's half-width there (+ right), the band it stands on, a fraction along
# that band, base scale over K, members (crags + the summit), how far it leans out from straight up (degrees))
SPIRES = [
    ("pk", 0.0, 4, 0.5, 3.9, 9, 0.0),          # the great peak, over the shell's widest band: one summit leads
    ("pf", 0.06, 2, 0.4, 2.8, 6, -10.0),       # the fore peak
    ("pa", -0.05, 6, 0.6, 2.9, 7, 8.0),        # the aft peak
    ("hf", 0.0, 1, 0.3, 2.0, 3, -25.0),        # the foothills fore and aft
    ("ha", 0.0, 8, 0.3, 2.0, 3, 25.0),
    ("rr1", 0.52, 3, 0.3, 2.6, 6, 28.0),       # the right ridge, fore to aft, spread out over the shell's flanks
    ("rr2", 0.55, 4, 0.9, 2.5, 5, 32.0),
    ("rr3", 0.52, 6, 0.2, 2.4, 5, 30.0),
    ("rr4", 0.46, 7, 0.7, 2.1, 4, 28.0),
    ("lr1", -0.50, 2, 0.65, 2.5, 5, 30.0),      # the left ridge, staggered against the right (a range, not a mirror)
    ("lr2", -0.55, 4, 0.3, 2.6, 6, 32.0),
    ("lr3", -0.53, 5, 0.9, 2.4, 5, 30.0),
    ("lr4", -0.46, 7, 0.4, 2.1, 4, 28.0),
]
assert sum(s[5] for s in SPIRES) == 68


def _body():
    items = [("beak", "aspidochelone_beak", "head", round(K * BEAK, 4))]
    items += [(f"n{i + 1}", "aspidochelone_crag", "body", round(K * v, 4)) for i, v in enumerate(NECK)]
    items += [(f"s{i + 1}", "aspidochelone_scute", "body", round(K * v, 4)) for i, v in enumerate(SHELL)]
    items += [("tc", "aspidochelone_crag", "tail", round(K * TAIL[0], 4)), ("tp", "aspidochelone_peak", "tail", round(K * TAIL[1], 4))]
    return CO.chain(items, name="body")


BODY = _body()
BAND = {st["id"]: st for st in BODY}


def _band_at(j, frac):
    """(z, half-width, half-height) a fraction along shell band j (1..9), read off its stave profile (widest at 21 u)."""
    st = BAND[f"s{j}"]
    zl = -frac * SCUTE["rear"]
    bulge = 1.0 - 0.06 * ((zl + 21.0) / 21.0) ** 2
    return st["p"][2] + zl * st["s"], SIDE * st["s"] * bulge, TOP * st["s"] * bulge


def _spire(name, xs, j, frac, base, n, lean, keep):
    z, w, h = _band_at(j, frac)
    x = xs * w
    y = h * math.sqrt(max(0.0, 1.0 - xs * xs)) * 0.97          # on the shell's skin (an ellipse), between its staves
    a = math.radians(lean)
    sideways = math.copysign(1.0, xs) if xs else 0.0
    up = CO._unit([math.sin(abs(a)) * sideways if xs else 0.0, math.cos(a), math.sin(-a) if not xs else 0.0])
    items = []
    crags = [i for i in range(1, n) if f"{name}_{i}" in keep]
    for i in crags:
        items.append((f"{name}_{i}", "aspidochelone_crag", "body", round(K * base * SPIRE_TAPER ** (i - 1), 4)))
    if f"{name}_top" in keep:
        s = items[-1][3] * SPIRE_TAPER if items else K * base * SPIRE_TAPER     # a lone summit is a low hill
        items.append((f"{name}_top", "aspidochelone_peak", "tail", round(s, 4)))
    if not items:
        return []
    lift = (5.0 + 0.7 * 26.0 * abs(math.sin(a))) * K * base         # a leaning crag's low corner (half-width 26 at scale 1) clears the shell
    return CO.chain(items, start=(x + up[0] * lift, y + up[1] * lift, z + up[2] * lift), back=up, side=(0.0, 0.0, 1.0), name=f"spire_{name}", first_at_start=False)


def _flipper(tag, sign, j, frac, root, n, taper, heading, sweep, keep):
    """A flipper off shell band j's rim: `heading` the root's way (degrees from straight out, + forward), turning back
    by `sweep` degrees by the tip: a scythe. The blade lies flat (in the shell's plane)."""
    z, w, _ = _band_at(j, frac)
    start = (sign * w * (1.02 if j < 6 else 1.1), 0.0, z)
    ids = [f"{tag}_{i}" for i in range(1, n + 1)] + [f"{tag}_tip"]
    have = [k for k in ids if k in keep]
    items = []
    for k in have:
        i = n + 1 if k.endswith("tip") else int(k.split("_")[1])
        part = "aspidochelone_fliptip" if k.endswith("tip") else "aspidochelone_paddle"
        items.append((k, part, "limb", round(K * root * taper ** (i - 1), 4)))
    if not items:
        return []

    def back(i):
        u = (i + 0.5) / (n + 1)            # by its place in the flipper as it stands: a short flipper still reaches out
        ang = math.radians(heading - sweep * u ** 1.3)
        return (sign * math.cos(ang), -DROOP, math.sin(ang))
    return CO.chain(items, start=start, back=back, side=(0.0, 0.0, 1.0), name=f"flip_{tag}", first_at_start=False)


FLIPPERS = [("fr", 1, 3, 0.3, FRONT_ROOT, FRONT_N, FRONT_TAPER, 18.0, 60.0), ("fl", -1, 3, 0.3, FRONT_ROOT, FRONT_N, FRONT_TAPER, 18.0, 60.0),
            ("hr", 1, 8, 0.55, HIND_ROOT, HIND_N, HIND_TAPER, -35.0, 30.0), ("hl", -1, 8, 0.55, HIND_ROOT, HIND_N, HIND_TAPER, -35.0, 30.0)]


def _all_ids():
    ids = [st["id"] for st in BODY]
    for s in SPIRES:
        ids += [f"{s[0]}_{i}" for i in range(1, s[5])] + [f"{s[0]}_top"]
    for f in FLIPPERS:
        ids += [f"{f[0]}_{i}" for i in range(1, f[5] + 1)] + [f"{f[0]}_tip"]
    return ids


ALL = _all_ids()
assert len(ALL) == 100 and len(set(ALL)) == 100, len(ALL)


# how many members each spire keeps at 50 and at 31 crystals: the range keeps its profile, the small ridges go first
AT50 = {"pk": 5, "pa": 4, "pf": 3, "rr1": 2, "rr2": 2, "lr2": 2, "lr3": 2, "rr3": 1, "lr1": 1, "hf": 1, "ha": 1, "rr4": 0, "lr4": 0}
AT31 = {"pk": 4, "pa": 3, "pf": 2, "lr2": 1}


def _spire_cuts(counts, orig, target):
    """Shorten the spires one member at a time toward `target` (members each keeps), the one furthest above its
    target for its height first, each time the crag right under the summit (the summit goes last of its spire)."""
    out = []
    while any(counts[k] > target.get(k, 0) for k in counts):
        name = max(counts, key=lambda k: ((counts[k] - target.get(k, 0)) / orig[k], -orig[k], k))
        n = counts[name]
        out.append(f"{name}_{n - 1}" if n > 1 else f"{name}_top")
        counts[name] -= 1
    return out


def _order():
    orig = {s[0]: s[5] for s in SPIRES}
    counts = dict(orig)
    o = ["tp", "tc"]                                                       # 100 -> 98: the tail
    o += ["hr_2", "hl_2", "fr_5", "fl_5"]                                  # 98 -> 94: a reach from behind each flipper's tip
    o += _spire_cuts(counts, orig, AT50)                                # 94 -> 50: the range shrinks, keeping its profile
    o += ["fr_4", "fl_4", "hr_1", "hl_1", "s9"]                            # 50 -> 45
    o += _spire_cuts(counts, orig, AT31)                                     # 45 -> 31: the four greatest peaks are left
    o += _spire_cuts(counts, orig, {})                                      # 31 -> 21: the mountains go
    o += ["hr_tip", "hl_tip", "fr_3", "fl_3", "fr_2", "fl_2", "s8", "s7", "fr_1", "fl_1", "fr_tip", "fl_tip", "s6", "s5", "s4", "s3",
          "s2", "s1", "n2", "n1"]                                          # 21 -> 1: the shell from behind; the beak is the last
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99 and set(ORDER) == set(ALL) - {"beak"}, (len(ORDER), set(ALL) - set(ORDER) - {"beak"})

# How it moves (science). Sea turtles FLY underwater: the front flippers are lift-based hydrofoils that beat down and
# up with the tip describing a figure of eight, the downstroke the power stroke; the hind flippers steer and trim.
# Large turtles beat about 0.3 Hz (from memory, not looked up; a cruising green or leatherback takes a stroke every
# 2 to 4 s). A kaiju beats more slowly: 0.12 Hz (chosen). The root reach turns +-0.26 rad (15 degrees, chosen) and
# the wave runs out along the flipper, each reach 0.06 of a cycle behind the one before (chosen), solved joint by
# joint so the reaches never part. One station gets one sine, so the figure of eight is a heave with a pitch a
# quarter cycle away (the formula's tilt), not the full feathering of a real flipper. The hind flippers trail a small out-of-phase
# beat; the shell and its mountains are land: they do not move; the beak nods a little with each stroke (chosen).
MOTION = {"kind": "flap", "frequency_hz": 0.12, "squeeze_share": 0.5,
          "front": {"chains": "flip_fr, flip_fl", "root_turn": 0.26, "joint_lag": 0.06, "lag": 0.0,
                    "formula": "solved joint by joint (motion()): the root reach turns +-0.26 rad about its crystal; each reach after it "
                               "heaves a quarter cycle and then 0.06 cycles later than the one before, its amplitude 1/cos(2 pi 0.06) "
                               "the one before, and pitches so its tail point carries the next reach's crystal"},
          "hind": {"chains": "flip_hr, flip_hl", "root_turn": 0.15, "joint_lag": 0.06, "lag": 0.5},
          "beak": {"amplitude": 0.02, "formula": "the beak heaves by 2% of the body's length with each stroke"},
          "source": "sea turtle aquatic flight (front-flipper lift-based flapping, the downstroke the power stroke): about 0.3 Hz for large "
                    "turtles, from memory, not looked up; the kaiju's 0.12 Hz, the turn, the lags and amplitudes chosen"}

COLONY = {"name": "Aspidochelone", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "leviathan",
          "premise": "The world turtle of legend: a sea turtle so vast its shell is an island, carrying a mountain range; it flies through the HyperSea on four great flippers.",
          "science": "Underwater flight: the front flippers are hydrofoils beating about 0.3 Hz in a large turtle (from memory), the hind flippers steer; here 0.12 Hz (chosen).",
          "motion": MOTION}


def layout(c):
    keep = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    keep.add("beak")
    out = [dict(st, p=list(st["p"]), q=list(st["q"])) for st in BODY if st["id"] in keep]
    for s in SPIRES:
        out += _spire(*s, keep)
    for f in FLIPPERS:
        out += _flipper(*f, keep)
    return out


def motion(c, sts):
    """Each station's share of the stroke (colony.MOTION_FORMULA), SOLVED JOINT BY JOINT along each flipper so every
    reach's crystal rides the tail point of the reach before it. With one sine a station, heave a_i sin(2 pi (f t -
    lag_i)) and tilt tau_i cos(...) about its crystal: the root reach only turns (a_0 = 0, tau_0 = root_turn); the
    next lags it a quarter cycle with a_1 = root_turn L_0; after that each lags the one before by joint_lag and
    a_{i+1} = a_i / cos(2 pi joint_lag), tau_i = -a_{i+1} sin(2 pi joint_lag) / L_i (L_i: crystal to next crystal)."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    body_len = abs(BODY[0]["p"][2] - BODY[-1]["p"][2])
    for name, ch in chains.items():
        if name.startswith("flip_"):
            mo = MOTION["front"] if name in ("flip_fr", "flip_fl") else MOTION["hind"]
            d = 2 * math.pi * mo["joint_lag"]
            lengths = [CO.load_part(st["part"])["rear"] * st["s"] for st in ch]
            a, lag = [0.0], [mo["lag"]]
            for i in range(1, len(ch)):
                if i == 1:
                    a.append(mo["root_turn"] * lengths[0])
                    lag.append(mo["lag"] + 0.25)
                else:
                    a.append(a[-1] / math.cos(d))
                    lag.append(lag[-1] + mo["joint_lag"])
            for i, st in enumerate(ch):
                m = CO.quat_matrix(st["q"])
                out_dir = (-m[0][2], -m[1][2], -m[2][2])
                hinge = CO._unit(CO._cross(out_dir, (0.0, 1.0, 0.0)))     # a positive tilt turns the reach's outward way toward +y
                if i == 0:
                    tau = -mo["root_turn"]
                else:
                    nxt = a[i] / math.cos(d)
                    tau = -nxt * math.sin(d) / lengths[i]
                out[st["id"]] = {"a": (0.0, a[i], 0.0), "lag": lag[i], "tilt": tau, "hinge": hinge}
        elif name == "body":
            for st in ch:
                if st["id"] == "beak":
                    out[st["id"]] = {"a": (0.0, MOTION["beak"]["amplitude"] * body_len, 0.0), "lag": 0.1}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Mass", "Gold")
RECIPE = [
    ({"part": "aspidochelone_peak", "chain": "spire"}, "Charge", "Gold"),   # the needle summits sting, snow-gold
    ({"part": "aspidochelone_crag", "id": r"(pk|pf|pa|hf|ha)_[12]"}, "Mass", "Jade"),   # the great peaks' forested feet
    ({"part": "aspidochelone_crag", "chain": "spire"}, "Mass", "Gold"),     # the range: rock, gold
    ({"part": "aspidochelone_scute"}, "Mass", "Gold"),                      # the shell: armour
    ({"part": "aspidochelone_beak"}, "Charge", "Ruby"),                     # the beak bites
    ({"id": "n[12]"}, "Space", "Jade"),                                     # the neck reaches
    ({"part": "aspidochelone_crag", "chain": "body"}, "Mass", "Jade"),      # the tail root
    ({"part": "aspidochelone_peak", "chain": "body"}, "Time", "Jade"),      # the tail point
    ({"chain": "flip_f", "id": r"f[rl]_1"}, "Time", "Jade"),                # the front flippers' roots drive the stroke
    ({"chain": "flip_f"}, "Space", "Jade"),                                 # the great blades: Space
    ({"chain": "flip_h"}, "Space", "Blue"),                                 # the hind rudders
]
