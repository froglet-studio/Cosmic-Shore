"""Basket star (Kaiju: 50 to 100 crystals): a small disc and five arms that fork, and fork, and fork, into a fan of
coiling tips, spread wider than three cells.

THE REAL ANIMAL: the basket star (Gorgonocephalus, a brittle star's cousin): a small pentagonal disc and five arms
that branch DICHOTOMOUSLY (each branch forks into two equal branches) over and over, thousands of branchlets in a
big one. By day it balls up; at night it climbs high, faces the current and spreads its arms into a bowl-shaped
filtering fan; a copepod that touches a branchlet is gripped by its hooklets and the tip coils round it like a watch
spring, then rolls it in to the mouth. A child draws: a star whose arms split into Y after Y, curly at every end.
THE HYPERSEA'S: one member a crystal, 100 at its top: the disc is five radial shields (one a fifth); each arm is
one thick reach (the column), a fork into two reaches, each forking again into a branch of two reaches that flares
on outward, each of those forking into two TIP members that are themselves the last fork: two tendrils coiling
inward. Every reach also carries a pair of fine coiled branchlets near its end, so the tree curls at EVERY scale and
every count: 80 coils at the tips and 110 branchlets along the reaches at 100. The fractal is the noun, pushed one
fork deeper than the members alone would give. It travels +z (into the current) with the fan open forward: every
level lifts a little more toward +z, so from the side it is a bowl and from ahead a five-fold tree of curls.

WHAT WITHERS (ORDER): the finest first, as a real one regrows its broken branchlets: the 40 tips round the five arms
in turn (100 -> 60); then the outer reach of every flaring branch (60 -> 40), their inner reach (40 -> 20), the
first fork's reaches (20 -> 10), the columns (10 -> 5), and the disc last of all. At 50 every arm still forks twice;
at 31 every arm is a curling Y with some second forks; every count lays out down to one shield.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
ARMS = 5
ARM_AT = [90.0 + 72.0 * k for k in range(ARMS)]
DISC_R = 20.0                          # where a shield's crystal sits from the centre, at scale 1
DISC_S = 1.0
FORKS = ("a", "b")
# The tree of one arm, level by level from the disc: (scales of the reaches between this fork and the next, degrees
# the two branches turn apart from their parent's way at the fork that starts them, degrees toward +z). Level 0 is
# the column (no fork before it); the last level is the tip member, itself the final fork into two coils.
LEVELS = [
    ([1.6], 0.0, [4.0]),               # the column: one thick reach (a real arm forks close to the disc)
    ([1.35], 26.0, [12.0]),             # first fork
    ([1.0, 0.9], 22.0, [20.0, 30.0]),   # second fork: two reaches each
    ([1.5], 46.0, [52.0]),             # the tips: the third fork, each a pair of coils (exaggerated: bigger than the twig they end)
]
BEND = 10.0                           # degrees a branch's second reach turns, on the way its fork turned it
CROTCH = 6.0                           # a fork's two branches start this far either side of the parent's end (scale 1)


def _paths(level):
    """The fork paths of a level: '' for the column, then 'a', 'b', then 'aa', 'ab', ..."""
    out = [""]
    for _ in range(level):
        out = [p + x for p in out for x in FORKS]
    return out


def _id(k, path, reach, level):
    if level == 0:
        return f"k{k}c"
    if level == len(LEVELS) - 1 or len(LEVELS[level][0]) == 1:
        return f"k{k}{path}"
    return f"k{k}{path}{reach}"


def _order():
    """Every member but the first shield, in the order it withers (first to go first): the finest first."""
    o = []
    ROUND = [0, 2, 4, 1, 3]
    for level in range(len(LEVELS) - 1, -1, -1):
        reaches = len(LEVELS[level][0])
        # spread each arm's losses over its tree: the last fork letter varies slowest
        paths = sorted(_paths(level), key=lambda p: p[::-1])
        for r in range(reaches, 0, -1):
            o += [_id(k, p, r, level) for p in paths for k in ROUND]
    o += [f"s{k}" for k in (4, 3, 2, 1)]
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99, len(ORDER)

# How it moves (science). A basket star does not swim: it clings and spreads a filtering fan into the current, and
# its arms flex slowly, branch by branch, to keep the fan facing the flow and to coil a tip round prey (Hendler,
# Miller, Pawson and Kier 1995, Sea Stars, Sea Urchins and Allies: Echinoderms of Florida and the Caribbean;
# Emson, Mladenov and Wilkie 1991 on Astrophyton feeding). The arms' flexing is a slow wave out along each arm, the
# fan "breathing" a few degrees; the numbers (0.12 Hz, a swing of 0.16 rad at the tips) are chosen, not measured.
MOTION = {"kind": "fan", "frequency_hz": 0.12,
          "arms": {"tilt_tip": 0.16, "tilt_pow": 1.0,
                   "formula": "a member at share u along its arm (0 the disc, 1 the tips) swings about its root by tilt_tip * u radians, square to the fan's axis; its crystal rides the tail of the member it grows from (solved joint by joint), so the lag and the heave build outward along every branch"},
          "source": "the fan and the coiling tips: Hendler et al. 1995 (Echinoderms of Florida and the Caribbean); the slow flexing wave and its numbers: chosen"}

COLONY = {"name": "Basket star", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 5, "becomes": "lionsmane",
          "premise": "A basket star wider than three cells: a small disc, five arms that fork and fork and fork into a bowl of eighty coiling tips.",
          "science": "Dichotomous arms spread at night into a filtering fan against the current; a branchlet a copepod touches coils round it (Hendler et al. 1995).",
          "motion": MOTION}


def _dir(az, lift):
    a, b = math.radians(az), math.radians(lift)
    return (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))


def _side(az):
    a = math.radians(az)
    return (-math.sin(a), math.cos(a), 0.0)


PARENT = {}


def _put(out, mid, part, role, start, az, lift, s, chain, u, parent=None):
    """A member whose front sits at `start`, trailing outward along (az, lift); returns its tail point."""
    p = CO.load_part(part)
    d = _dir(az, lift)
    at = [start[i] + d[i] * (p["front"] - p["nest"]) * s for i in range(3)]
    out[mid] = {"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in at], "q": CO.quat_facing([-v for v in d], _side(az)),
                "s": round(s, 4), "chain": chain, "u": u}
    PARENT[mid] = parent
    return [at[i] + d[i] * p["rear"] * s for i in range(3)]


def _full():
    """Every station of the whole animal (100), each placed by its place in the tree alone."""
    out = {}
    last = len(LEVELS) - 1
    for k, az in enumerate(ARM_AT):
        s0 = K * DISC_S
        start = [math.cos(math.radians(az)) * (DISC_R - 2.6) * s0, math.sin(math.radians(az)) * (DISC_R - 2.6) * s0, 0.0]
        end = _put(out, f"s{k}", "basket_star_disc", "body", start, az, 0.0, s0, f"disc{k}", 0.0)

        def grow(level, path, base, az0, sign=0.0, parent=None):
            scales, _, lifts = LEVELS[level]
            part = "basket_star_tip" if level == last else "basket_star_arm"
            role = "tail" if level == last else "limb"
            e, up = base, parent
            for r, sc in enumerate(scales):
                if r:
                    az0 += sign * BEND           # a branch of two reaches flares on outward: a candelabra, not a stick
                mid = _id(k, path, r + 1, level)
                e = _put(out, mid, part, role, e, az0, lifts[r], K * sc, f"arm{k}",
                         round((level + (r + 1) / len(scales)) / len(LEVELS), 3), up)
                up = mid
            if level < last:
                nxt = LEVELS[level + 1]
                sd = _side(az0)
                for j, x in enumerate(FORKS):
                    sign = -1.0 if j == 0 else 1.0
                    st = [e[i] + sd[i] * sign * CROTCH * K * nxt[0][0] for i in range(3)]
                    grow(level + 1, path + x, st, az0 + sign * nxt[1], sign, up)
        grow(0, "", end, az, parent=f"s{k}")
    return out


FULL = _full()
assert len(FULL) == 100


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("s0")
    return [dict(FULL[m]) for m in FULL if m in have]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _solve():
    """Each station's motion, solved JOINT BY JOINT from the disc out: a member's crystal rides the tail point of the
    member it grows from (that tail moves by the parent's heave plus the parent's tilt swinging its length), and the
    member itself tilts about the axis that swings its own tail along the fan's axis. Returns {id: numbers}."""
    out = {}
    tilt_tip = MOTION["arms"]["tilt_tip"]
    for mid, st in FULL.items():                         # FULL is in tree order: every parent before its children
        par = PARENT.get(mid)
        if st["chain"].startswith("disc"):
            out[mid] = {"a": (0.0, 0.0, 0.0), "lag": 0.0, "tilt": 0.0, "hinge": (1.0, 0.0, 0.0)}
            continue
        # where the parent's tail goes: S sin(2 pi f t) + Cc cos(2 pi f t)
        pm = out[par]
        tail = CO.tail_point(FULL[par])
        r = [tail[i] - FULL[par]["p"][i] for i in range(3)]
        v = _cross(pm["hinge"], r)
        L = 2 * math.pi * pm["lag"]
        S = [pm["a"][i] * math.cos(L) + pm["tilt"] * v[i] * math.sin(L) for i in range(3)]
        Cc = [-pm["a"][i] * math.sin(L) + pm["tilt"] * v[i] * math.cos(L) for i in range(3)]
        # the one sine that comes nearest: a sin(2 pi (f t - lag)) = a cos(2 pi lag) sin - a sin(2 pi lag) cos
        best = max((sum((S[i] * math.cos(x) - Cc[i] * math.sin(x)) ** 2 for i in range(3)), x)
                   for x in [2 * math.pi * j / 720 for j in range(720)])[1]
        a = tuple(S[i] * math.cos(best) - Cc[i] * math.sin(best) for i in range(3))
        # its own swing: about the axis that carries its tail along the fan's axis (z, made square to the member)
        d = [-CO.quat_matrix(st["q"])[i][2] for i in range(3)]
        z_perp = [(1.0 if i == 2 else 0.0) - d[2] * d[i] for i in range(3)]
        h = _cross(d, z_perp)
        n = math.sqrt(sum(x * x for x in h)) or 1.0
        out[mid] = {"a": a, "lag": (best / (2 * math.pi)) % 1.0, "tilt": tilt_tip * st["u"] ** MOTION["arms"]["tilt_pow"],
                    "hinge": tuple(x / n for x in h)}
    return out


def motion(c, sts):
    """Every reach swings a little about its root and rides the tail of the reach it grows from (solved joint by
    joint, so the wave runs out along every branch of the tree without its joints opening)."""
    if not hasattr(motion, "memo"):
        motion.memo = _solve()
    return {st["id"]: motion.memo[st["id"]] for st in sts}


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Space", "Blue")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "basket_star_disc"}, "Mass", "Ruby"),      # the disc's radial shields: the armoured centre, a ruby star
    ({"part": "basket_star_tip"}, "Charge", "Ruby"),     # the coiling tips grip with hooklets and sting: ruby ends
    ({"id": r"k\dc"}, "Time", "Blue"),                 # each arm's column: the root that flexes the fan, its rhythm
    ({"part": "basket_star_arm"}, "Space", "Blue"),      # every forking reach: the fan that spreads and thins, blue
]
