"""Trilobite (Kaiju: 50 to 100 crystals): a trilobite longer than three cells: a half-moon head shield whose genal
spines sweep back past the tail, sixteen three-lobed segments, a tail shield, and a fringe of legs beating in a wave.

THE REAL ANIMAL: a trilobite's armour is three-lobed lengthwise (the raised axial lobe and the two flat pleural lobes)
and three-part from front to back (cephalon, thorax, pygidium). Olenellus and Paradoxides carry long genal spines from
the head shield's rear corners and many thoracic segments (Olenellus up to 18; Paradoxides 16 to 21, from memory, not
looked up). Under every segment hangs a pair of biramous limbs, a walking branch and a gill branch (Triarthrus,
Olenoides). A child draws: a half-moon head, a bug's body in stripes with a ridge down the middle, two long horns
swept back from the head, a little tail plate, and lots of tiny legs.
THE HYPERSEA'S: one member a crystal, 100 at its top: the cephalon (one member, the half-moon), 16 axial rings, 32
pleurae (the side lobes, each a blade swept further back the further back it sits), 32 limbs (the fringe), the
pygidium, two genal spines of 7 reaches each and two antennae of 2 reaches (the same spine part, finer).
EXAGGERATED (bonkers on purpose): the genal spines run 1.2 times the whole body back (a real Olenellus's reach about
to mid-thorax), the pleural tips are drawn into knives that sweep back up to 44 degrees, and the legs reach a third
past the shield's rim, so the fringe shows from above.

WHAT WITHERS: from the back, the way a trilobite grew run in reverse: new thoracic segments are released from the
front of the pygidium at each moult (anamorphosis: Hughes, Minelli and Fusco 2006, Evolution and Development 8:438),
so the youngest segment, the one just ahead of the pygidium, goes first: its two limbs, then its pleurae, then its
ring; the pygidium closes up behind the ring ahead. Between segments the genal spines shorten from their tips and the
antennae from theirs. At 50 it is a trilobite of 8 segments with legs on 6 and spines 4 reaches long; at 31 one of 5
segments, legs on 3, spines still 3 reaches (longer than the body). Below that the legs, spines and segments go in
turn; the pygidium is the last but one, the cephalon the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
S = 2.0 * K                          # the trunk's scale: the head shield is 400 u wide at 1, ~4,000 u here
SEGS = 16
RING = [S * (1.0 - 0.022 * i) for i in range(SEGS)]          # rings narrow toward the tail (by place)
PLEURA_OVER = 1.15                   # a pleura's scale over its ring's: its blade a touch wider than the ring is long (they overlap)
LIMB_OVER = 0.85                     # a limb's scale over its ring's: it reaches past the pleural tip (the fringe, exaggerated)
SWEEP = [math.radians(6.0 + 30.0 * (i / (SEGS - 1)) ** 1.3) for i in range(SEGS)]   # each pleura's sweep back, by place (chosen)
LIMB_SWEEP = [0.5 * a for a in SWEEP]
DROOP = math.radians(14.0)            # the pleurae slope down from the axial furrow: the shield is an arch across (chosen)
LIMB_DROP = math.radians(24.0)       # the limbs hang this far out of the shield's plane
LIMB_Y = -14.0                       # ... from a seat this far below the plane (at the ring's scale)
SPINE = 7
SPINE_S = [S * 1.12 * 0.93 ** i for i in range(SPINE)]
SPINE_OUT = [0.20, 0.13, 0.08, 0.04, 0.01, -0.02, -0.04]     # each reach's way outward (x share): out, then in parallel, then in a touch
SPINE_DOWN = [0.10, 0.10, 0.08, 0.06, 0.04, 0.02, 0.0]   # ... and its way down: the spines arch down off the shield's plane, so from ahead the shield reads as a vault, not a line
ANT = 2
ANT_S = [S * 0.62, S * 0.5]
PYG = 0.9 * 2.0 * S          # drawn at half size (parts/trilobite_pygidium.py G)
CEPH = 2.0 * S               # drawn at half size (parts/trilobite_cephalon.py G)


def _order():
    o = []
    seg = lambda i, legs=True: ([f"ll{i}", f"lr{i}"] if legs else []) + [f"pl{i}", f"pr{i}", f"r{i}"]
    spine = lambda j: [f"sl{j}", f"sr{j}"]
    # 100 -> 50: the eight youngest segments, the spines' tips between, then the legs of segments 8 and 7
    o += seg(16) + seg(15) + spine(7) + seg(14) + seg(13) + spine(6) + seg(12) + seg(11) + spine(5) + seg(10) + seg(9)
    o += ["ll8", "lr8", "ll7", "lr7"]
    # 50 -> 31
    o += ["ll6", "lr6", "ll5", "lr5"] + seg(8, False) + ["al2", "ar2", "ll4", "lr4"] + seg(7, False) + spine(4) + seg(6, False)
    # 31 -> 1
    o += ["ll3", "lr3"] + seg(5, False) + ["ll2", "lr2", "al1", "ar1"] + seg(4, False) + spine(3) + ["ll1", "lr1"] + seg(3, False)
    o += spine(2) + seg(2, False) + ["pl1", "pr1"] + spine(1) + ["r1", "pyg"]
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99, (len(ORDER), len(set(ORDER)))

# How it moves (science). A trilobite walked and swam on its biramous limbs, beating them in a METACHRONAL wave: each
# limb pair a fixed fraction of a cycle after its neighbour, so a wave of stroke runs along the body. Trackways
# (Diplichnites, Cruziana: Seilacher 1985, Trace fossil analysis) show many limbs in step in a wave; in living
# arthropods with a long row of limbs (branchiopods, Limulus's gill flaps) the wave runs from the tail forward, about a
# tenth of a cycle per segment (from memory, not looked up). Here each limb swings fore and aft about its seat
# (a = along the body; tilt about the vertical a quarter cycle from it), the wave running tail to head at 0.1 cycle a
# segment (from memory), 0.3 Hz (chosen: a kaiju beats slowly). The shield is rigid; the genal spines and antennae
# trail the beat in a small wave (chosen).
MOTION = {"kind": "metachronal", "frequency_hz": 0.3, "squeeze_share": 0.5,
          "limbs": {"chain": "limb*", "amplitude": 0.12, "lag_per_segment": 0.1, "runs": "tail to head",
                    "formula": "limb pair i (1 at the head) swings along the body by amplitude * its length * sin(2 pi (f t - 0.1 (17 - i))) and turns about the vertical by the stroke's angle a quarter cycle later"},
          "spines": {"chains": "genal*, antenna*", "tilt_tip": 0.05, "tilt_pow": 1.0, "lag_cycles": 0.2,
                     "formula": "reach k of n turns by tilt_tip * ((k + 1) / n) radians about its own crosswise axis; its crystal heaves by the amplitude and lag that keep it on the tail of reach k - 1 (solved joint by joint)"},
          "source": "Biramous limbs: Whittington 1975 (Olenoides) and Cisne 1975 (Triarthrus), from memory, not looked up; metachronal trackways: "
                    "Seilacher 1985; lag per segment from memory; frequency and amplitudes chosen"}

COLONY = {"name": "Trilobite", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "kraken",
          "premise": "A trilobite longer than three cells: a half-moon head shield with genal spines that sweep back past its tail, sixteen three-lobed segments, and a fringe of legs beating in a wave.",
          "science": "Three lobes across, three parts along; biramous limbs beating in a metachronal wave tail to head, a tenth of a cycle a segment (trackways: Seilacher 1985).",
          "motion": MOTION}


def _trunk(have):
    """The cephalon, the rings still here (always 1..n: they wither from the back), and the pygidium closing up behind."""
    n = sum(1 for i in range(1, SEGS + 1) if f"r{i}" in have)
    items = [("ceph", "trilobite_cephalon", "head", round(CEPH, 4))]
    items += [(f"r{i}", "trilobite_ring", "body", round(RING[i - 1], 4)) for i in range(1, n + 1)]
    if "pyg" in have:
        items.append(("pyg", "trilobite_pygidium", "tail", round(PYG, 4)))
    return CO.chain(items, name="axis")


def _side(ring, i, sign, have):
    """Segment i's pleura and limb on one side (sign +1 right, -1 left), set by the ring's place and scale."""
    out, s = [], ring["s"]
    z_mid = ring["p"][2] - 0.5 * 33.0 * s
    lr = "lr"[sign < 0]
    if f"p{lr}{i}" in have:
        a = SWEEP[i - 1]
        d = (sign * math.cos(a) * math.cos(DROOP), -math.sin(DROOP), -math.sin(a) * math.cos(DROOP))
        out.append({"id": f"p{lr}{i}", "part": "trilobite_pleura", "role": "body", "p": [round(sign * 58.0 * s, 2), 0.0, round(z_mid, 2)],
                    "q": CO.quat_facing([-v for v in d], (0.0, 0.0, 1.0)), "s": round(s * PLEURA_OVER, 4), "chain": f"pleura{lr}", "u": round(i / SEGS, 4)})
    if f"l{lr}{i}" in have:
        a = LIMB_SWEEP[i - 1]
        d = (sign * math.cos(a) * math.cos(LIMB_DROP), -math.sin(LIMB_DROP), -math.sin(a) * math.cos(LIMB_DROP))
        out.append({"id": f"l{lr}{i}", "part": "trilobite_limb", "role": "limb", "p": [round(sign * 46.0 * s, 2), round(LIMB_Y * s, 2), round(z_mid, 2)],
                    "q": CO.quat_facing([-v for v in d], (0.0, 1.0, 0.0)), "s": round(s * LIMB_OVER, 4), "chain": f"limb{lr}", "u": round(i / SEGS, 4)})
    return out


def _spine(sign, ceph, have):
    n = sum(1 for j in range(1, SPINE + 1) if f"s{'lr'[sign < 0]}{j}" in have)
    if not n:
        return []
    lr = "lr"[sign < 0]
    start = (sign * 98.0 * ceph["s"], 0.0, ceph["p"][2] - 38.0 * ceph["s"])           # the genal angle (parts/trilobite_cephalon.py)
    back = lambda j: (sign * SPINE_OUT[j], -SPINE_DOWN[j], -1.0)
    items = [(f"s{lr}{j}", "trilobite_spine", "tail", round(SPINE_S[j - 1], 4)) for j in range(1, n + 1)]
    return CO.chain(items, start=start, back=back, side=(1.0, 0.0, 0.0), name=f"genal{lr}", first_at_start=False)


def _antenna(sign, ceph, have):
    lr = "lr"[sign < 0]
    n = sum(1 for j in range(1, ANT + 1) if f"a{lr}{j}" in have)
    if not n:
        return []
    start = (sign * 20.0 * ceph["s"], 0.0, ceph["p"][2] + 31.0 * ceph["s"])           # under the brow
    way = [(sign * 0.22, 0.0, 1.0), (sign * 0.42, 0.0, 1.0)]                          # forward, curving out
    items = [(f"a{lr}{j}", "trilobite_spine", "limb", round(ANT_S[j - 1], 4)) for j in range(1, n + 1)]
    return CO.chain(items, start=start, back=lambda j: way[j], side=(0.0, 0.0, 1.0), name=f"antenna{lr}", first_at_start=False)


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("ceph")
    trunk = _trunk(have)
    out = list(trunk)
    ceph = trunk[0]
    for st in trunk:
        if st["part"] == "trilobite_ring":
            i = int(st["id"][1:])
            out += _side(st, i, 1, have) + _side(st, i, -1, have)
    for sign in (1, -1):
        out += _spine(sign, ceph, have) + _antenna(sign, ceph, have)
    return out


def motion(c, sts):
    """The limbs swing fore and aft about their seats, a tenth of a cycle a segment, the wave running tail to head;
    the spines and antennae trail a small wave; the shield is rigid."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    lm = MOTION["limbs"]
    for name, ch in chains.items():
        if name.startswith("limb"):
            for st in ch:
                i = int(st["id"][2:])
                length = CO.load_part(st["part"])["rear"] * st["s"]
                amp = lm["amplitude"] * length
                out[st["id"]] = {"a": (0.0, 0.0, amp), "lag": lm["lag_per_segment"] * (SEGS + 1 - i),
                                 "tilt": math.atan(2.0 * amp / length) * (1.0 if st["p"][0] > 0 else -1.0), "hinge": (0.0, 1.0, 0.0)}
        elif name.startswith(("genal", "antenna")):
            # solved joint by joint: each reach turns by its own tilt (growing to the tip, chosen), and its crystal is
            # given the amplitude and lag that put it on the tail of the reach before it (a sin + L tilt cos = R sin(x + phi))
            sp = MOTION["spines"]
            a_prev, lag_prev, tilt_prev, l_prev = 0.0, sp["lag_cycles"], 0.0, 0.0
            for k, st in enumerate(ch):
                m = CO.quat_matrix(st["q"])
                d = (-m[0][2], -m[1][2], -m[2][2])                                  # the way the reach trails
                hinge = CO._unit(CO._cross(d, (0.0, 1.0, 0.0)))                     # a positive turn lifts its tail toward +y
                if k == 0:
                    amp, lag = 0.0, sp["lag_cycles"]
                else:
                    sn, cs = a_prev, l_prev * tilt_prev                             # the tail's heave: sn sin x + cs cos x
                    amp = math.hypot(sn, cs)
                    lag = lag_prev - math.atan2(cs, sn) / (2 * math.pi)
                tilt = sp["tilt_tip"] * ((k + 1) / len(ch)) ** sp["tilt_pow"]
                out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": lag, "tilt": tilt, "hinge": hinge}
                a_prev, lag_prev, tilt_prev, l_prev = amp, lag, tilt, CO.load_part(st["part"])["rear"] * st["s"]
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Mass", "Jade")
RECIPE = [
    ({"part": "trilobite_cephalon"}, "Mass", "Jade"),     # the head shield: armour
    ({"part": "trilobite_pygidium"}, "Mass", "Jade"),     # the tail shield
    ({"part": "trilobite_ring"}, "Mass", "Gold"),         # the axial lobe: a gold ridge down the back
    ({"part": "trilobite_pleura"}, "Mass", "Jade"),       # the pleural lobes: jade armour
    ({"part": "trilobite_limb"}, "Time", "Blue"),         # the beating fringe: Time, blue
    ({"id": "a[lr][0-9]"}, "Space", "Ruby"),              # the antennae reach: Space, ruby tips
    ({"id": "s[lr][5-7]"}, "Charge", "Ruby"),             # the genal spines' tips: ruby stings
    ({"id": "s[lr][1-4]"}, "Charge", "Jade"),             # their roots run on from the jade shield
]
