"""Moon Mola (Big: 3 to 10 crystals): a great round, flat disc of a body that looks cut off behind its fins, one tall
fin above and its twin below beating in step, the scalloped clavus where a tail should be, and a small pursed mouth
and ringed lens at the front.

THE REAL ANIMAL (Mola mola, the ocean sunfish): the heaviest bony fish (to about 2,300 kg: from memory, not looked
up). A child draws: a round plate with a fin sticking up, a fin sticking down, a wavy edge behind and a dot of an eye.
Its body is a deep, flat disc about as tall as long; the caudal fin never develops, and the clavus, a scalloped
rudder grown from dorsal and anal fin rays, stands in its place (Johnson and Britz 2005, Biol. Bull. 209:6). It swims
by flapping the tall dorsal and anal fins together, a lift-based stroke like a pair of wings (Watanabe and Sato 2008,
PLoS ONE 3:e3446).
THE HYPERSEA'S: a moon of the HyperSea that drifts. The whole icon lies in ONE plane (the side view): the disc, both
fins and the clavus; only the two small paddles stand across it. Exaggerated where it counts: the fins run on for two
blade reaches and a tip, so tip to tip it is about twice as tall as it is long (the real fish about 1.4 times).

WHAT WITHERS: the fin tips go first, then the middle reaches, then the inner reaches, outside in, each fin a step behind
its twin; then the paddles; then the clavus; the fins' roots are the last thing the disc loses. While no fin reach is
left (4 crystals and fewer) the roots stand ROOT_TALL times taller, so at 3 crystals it is the disc, two tall fins and
the clavus (the whole cut-off sunfish), at 2 a disc with its two tall fins, and at 1 the disc alone, which becomes the
14-prism Mola rung body (its closest relative on the ladder). The fins stand nearly upright (BEND), as a mola's do: the
swept sickles of the first version read as a sea turtle's flippers in the 2026-12-24 naming test.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 3.0                                   # the body's scale: disc, fin roots, clavus and paddles
FIN = [2.66, 2.1, 1.95]                    # each fin reach's own scale, by its place: inner, middle, tip
AT = {"finroot": -13.5, "clavus": -21.6, "pec": -7.0}     # where each body member's crystal sits behind the disc's, at scale 1
ROOT_TALL = 1.5                           # the fin roots' scale over S while the colony has no fin reach (3 and 4 crystals): the
                                          # two tall fins are what names a sunfish, so the roots stand in for them (chosen)
SWEEP = math.radians(12.0)                # the fins' sweep back, as in sunfish_finroot
BEND = [math.radians(a) for a in (4.0, 8.0, 13.0)]      # each reach's own sweep, by its place (chosen: about 8 degrees a joint)
ORDER = ["disc", "finroot", "clavus", "pec", "fa1", "fb1", "fa2", "fb2", "fa3", "fb3"]     # the c-th id joins at c crystals

# How it swims (science; numbers from memory, not looked up, unless cited). The ocean sunfish beats its dorsal and
# anal fins together, side to side, as lift-making foils; the body barely bends and the clavus trims as a rudder
# (Watanabe and Sato 2008, PLoS ONE 3:e3446, from accelerometers on wild fish). Stroke frequency in adults is a few
# tenths of a hertz, faster in small fish (from memory: chosen 0.45 Hz). The fins swing about their roots by about
# 25 degrees each way (chosen); the two swing to the SAME side at the same instant, mirror images across the disc's
# midline, the way a bird's wings are mirror images across its body; the disc answers with a small opposite sway.
MOTION = {"kind": "flap", "squeeze_share": 0.4, "plane": "across the icon plane (colony x)", "frequency_hz": 0.45,
          "fin_swing_deg": 25.0, "body_sway": 0.012,
          "formula": "each fin station: x(t) = (r - r_root) * sin(swing) * sin(2 pi f t), tilt = +/- swing about the travel axis "
                     "through the fin's root, in step with the heave; the disc and the clavus sway the other way by body_sway * L",
          "source": "Watanabe and Sato 2008, Functional dorsoventral symmetry in relation to lift-based swimming in the ocean sunfish Mola mola, PLoS ONE 3:e3446"}

COLONY = {"name": "Moon Mola", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "mola",
          "premise": "A moon of the HyperSea that drifts: a vast round disc cut off behind, a tall fin above and its twin below beating as one, a scalloped rudder where a tail should be.",
          "science": "Lift-based swimming by synchronous dorsal and anal fin flapping (Watanabe and Sato 2008); the clavus grown from dorsal and anal fin rays in place of a tail (Johnson and Britz 2005).",
          "motion": MOTION}

FACE = CO.quat_facing((0.0, 0.0, 1.0), (1.0, 0.0, 0.0))


def _fin(name, sign, ids):
    """One fin's chain: from the fin root's hand-over point, outward and swept back, in the icon plane."""
    out_r = 31.0                                                 # sunfish_finroot's OUT
    zc = -4.2 - (out_r - 17.6) * math.tan(SWEEP)
    start = (0.0, sign * out_r * S, (AT["finroot"] + zc) * S)
    d = lambda i: (0.0, sign * math.cos(BEND[i]), -math.sin(BEND[i]))     # each reach turns a little further back: a sickle
    parts = ["sunfish_fin", "sunfish_fin", "sunfish_fintip"]
    items = [(ids[i], parts[i], "fin", FIN[i]) for i in range(len(ids))]
    return CO.chain(items, start=start, back=d, side=(1.0, 0.0, 0.0), name=name, first_at_start=False)


def layout(c):
    have = ORDER[:c]
    out = [{"id": "disc", "part": "sunfish_disc", "role": "head", "p": [0.0, 0.0, 0.0], "q": FACE, "s": S, "chain": "spine", "u": 0.0}]
    bare = not any(i.startswith("f") and i != "finroot" for i in have)      # no fin reach yet: the roots stand tall alone
    for mid, part, role in (("finroot", "sunfish_finroot", "body"), ("clavus", "sunfish_clavus", "tail"), ("pec", "sunfish_pec", "body")):
        if mid in have:
            s = round(S * ROOT_TALL, 4) if (mid == "finroot" and bare) else S
            out.append({"id": mid, "part": part, "role": role, "p": [0.0, 0.0, round(AT[mid] * S, 2)], "q": FACE, "s": s,
                        "chain": "spine", "u": round(-AT[mid] / -AT["clavus"], 4)})
    for name, sign, ids in (("fin_a", 1.0, ["fa1", "fa2", "fa3"]), ("fin_b", -1.0, ["fb1", "fb2", "fb3"])):
        mine = [i for i in ids if i in have]
        if mine:
            out += _fin(name, sign, mine)
    return out


def motion(c, sts):
    """The fins swing about their roots (a line along the travel axis at the root's radius), both to the same side at
    once, tilting with the heave (tilt_lag = lag + 0.25 keeps tilt and heave one rigid turn); the body sways back."""
    sw = math.radians(MOTION["fin_swing_deg"])
    L = 44.0 * S
    out = {}
    r_root = 31.0 * S                     # the hinge: where the fin root hands the blade to the fin chain
    for st in sts:
        if st["chain"].startswith("fin_"):
            r = abs(st["p"][1])
            sign = 1.0 if st["p"][1] > 0 else -1.0
            out[st["id"]] = {"a": ((r - r_root) * math.sin(sw), 0.0, 0.0), "lag": 0.0, "tilt": -sign * sw,
                             "tilt_lag": 0.25, "hinge": (0.0, 0.0, 1.0)}
        else:
            out[st["id"]] = {"a": (-MOTION["body_sway"] * L, 0.0, 0.0), "lag": 0.0, "sq": (1.0, 0.97)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Mass", "Ruby")
RECIPE = [
    ({"part": "sunfish_disc"}, "Mass", "Ruby"),      # the disc: the heaviest bony fish, all bulk: Mass, true science
    ({"part": "sunfish_finroot"}, "Mass", "Ruby"),   # the fins' deep roots, the engine's mass
    ({"part": "sunfish_clavus"}, "Time", "Jade"),    # the rudder that keeps the beat's trim: Time
    ({"part": "sunfish_pec"}, "Mass", "Ruby"),       # the small paddles on the heavy flanks
    ({"id": "f[ab]1"}, "Mass", "Ruby"),              # the inner reaches: the broad, heavy blade
    ({"id": "f[ab]2"}, "Time", "Gold"),              # the middle reaches carry the stroke: Time
    ({"part": "sunfish_fintip"}, "Space", "Blue"),   # the tips reach furthest: Space
]
