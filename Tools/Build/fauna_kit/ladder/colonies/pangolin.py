"""Pangolin (Giant: 20 to 30 crystals): a small pointed snout, a body of stacked whorls of big overlapping scales (a
walking pine cone), two pairs of limbs with great digging claws, and a long thick scaled tail ending in a dagger.

THE REAL ANIMAL: a pangolin (Manidae) is a mammal clad in overlapping keratin scales, the free edge of each lying
over the roots of the next row like a pine cone's; a small conical head with a long sticky tongue; huge curved fore
claws for tearing open termite mounds; a tail as long as the body or longer, thick at the root. Threatened, it rolls
into a tight ball with the tail wrapped over the face. A child draws: a pine cone with a pointed nose, little claws,
and a long tail curling down.
THE HYPERSEA'S: each crystal grows one WHORL of scales: a cone flaring back so the next whorl nests inside it, every
whorl turned half a scale from the last so the rows interleave. Exaggerated on purpose: the scales flare out like an
artichoke's leaves (a real pangolin's lie flat), the whorls are huge against the needle snout, the claws are as long
as the limbs, the tail is longer than the body and already curls down toward the ball it rolls into.

WHAT WITHERS: alternately a tail whorl and a body whorl, from the tail's tip-side middle and the body's rear, so the
cone and the tail keep their proportions, and the neck whorl at 12; then the tail's last whorls, the fore claws, the
body's last whorls, the tail tip. The snout and the hind whorl with its claws are the last: a pangolin at 30, at 20
and at 11 (snout, fore claws, two great whorls, hind claws, five tail whorls and the dagger tip), a snout alone at 1.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

# Head first, every member at the top count, with its scale (by its PLACE: survivors keep their size) and its
# direction: theta is how far the trailing chain turns from straight back (+ = toward +y, the side view's up).
BODY = [3.5, 4.4, 5.3, 6.0, 6.4, 6.5, 6.3, 5.8, 5.0, 4.3]       # the cone swells behind the shoulders and closes to the hips: a plump oval
TAIL = [round(3.9 - 0.17 * i, 3) for i in range(15)]            # thick at the root, tapering to the tip
TOP = ([("snout", "pangolin_snout", "head", 2.6, 0.22), ("n1", "pangolin_scale", "body", 2.9, 0.19), ("fore", "pangolin_claw", "body", 3.7, 0.16)]
       + [(f"b{i + 1}", "pangolin_scale", "body", s, 0.13 - 0.26 * i / 9.0) for i, s in enumerate(BODY)]
       + [("hind", "pangolin_claw", "body", 4.1, -0.16)]
       + [(f"t{i + 1}", "pangolin_scale", "tail", s, -0.2 - 0.7 * i / 14.0) for i, s in enumerate(TAIL)]
       + [("tip", "pangolin_tip", "tail", 1.7, -0.98)])
TWIST = 30.0         # degrees each whorl is turned from the one ahead: half a scale, so the rows interleave like a pine cone's.
                     # By the parity of its place in the CURRENT chain, so neighbours always interleave: when a whorl withers,
                     # the whorls behind it turn half a scale about their own axis as they close up.
CLAW_ROLL = 0.0      # the claw whorls' limbs stand 15 or 45 degrees off the side plane's up (by the whorl's parity): one
                     # limb of each pair shows above the body and one below, in every view

# The wither order, first to go first (the snout is what is left at 1; the last before it is the hind whorl).
ORDER = ["t15", "b10", "t13", "b9", "t11", "t14", "b8", "t9", "b7", "t7",          # 30 -> 20
         "t12", "b6", "t5", "b5", "t3", "t10", "b4", "n1", "b3",                   # 20 -> 11
         "t8", "t6", "t4", "b2", "t2", "fore", "b1", "t1", "tip", "hind"]          # 11 -> 1: the hind whorl and its claws are the last of the body

# How it moves. The real animal walks (a slow bipedal gait on the hind legs in ground pangolins, the tail as a
# counterweight) and, threatened, CURLS: the spine flexes from the head to the tail until the tail wraps over the
# face. The curl itself has no swimming mechanism to borrow, so our motion is BONKERS ON PURPOSE: a slow curl wave,
# a flexion that runs from the snout down the body and out to the tail tip, each whorl pitching toward the belly and
# back, the amplitude growing toward the tail (the tail does most of the curling, as in the roll-up). The whorls'
# scales lift and settle with it (each whorl breathes across, 1.0 -> 1.12: a pangolin raises its scales when
# alarmed). Numbers chosen, not measured: 0.22 Hz, amplitude 0.08 of the body length at the tip, growing with the
# square of the share, a wave 1.3 body lengths long.
MOTION = {"kind": "curl wave (bonkers on purpose)", "frequency_hz": 0.22, "squeeze_share": 0.5, "amplitude_tail": 0.08, "amplitude_pow": 2.0,
          "wavelength": 1.3, "scale_lift": [1.0, 1.12],
          "formula": "y(u, t) = amplitude_tail * L * u^2 * sin(2 pi (u / wavelength - frequency_hz * t)); each whorl scaled across 1.0 -> 1.12 -> 1.0 once a cycle",
          "source": "chosen: the roll-up (volvation) of pangolins as a travelling flexion; scales raised when alarmed (Kingdon field guide, from memory, not looked up)"}

COLONY = {"name": "Pangolin", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "whale",
          "premise": "A walking pine cone: whorl on whorl of flaring keratin scales, a needle snout, hooked digging claws and a long tail curling toward the ball it rolls into.",
          "science": "Keratin scales overlapping in rows; huge fore claws for digging; a tail longer than the body; rolls into a ball when threatened (volvation).",
          "motion": MOTION}

_BY_ID = {m[0]: m for m in TOP}


def members(c):
    gone = set(ORDER[:len(TOP) - c])
    return [m for m in TOP if m[0] not in gone]


def _rot(v, axis, ang):
    c, s = math.cos(ang), math.sin(ang)
    d = sum(v[i] * axis[i] for i in range(3))
    x = [axis[1] * v[2] - axis[2] * v[1], axis[2] * v[0] - axis[0] * v[2], axis[0] * v[1] - axis[1] * v[0]]
    return [v[i] * c + x[i] * s + axis[i] * d * (1 - c) for i in range(3)]


def _raw(c):
    """The chain with the snout's crystal at the origin."""
    ms = members(c)
    out = _chain(ms)
    for j, st in enumerate(out):
        th = _BY_ID[st["id"]][4]
        fwd = (0.0, -math.sin(th), math.cos(th))
        ang = math.radians(TWIST * (j % 2) + (CLAW_ROLL if st["part"] == "pangolin_claw" else 0.0))
        st["q"] = CO.quat_facing(fwd, _rot([1.0, 0.0, 0.0], fwd, ang))
        st["chain"] = "tail" if st["role"] == "tail" else "spine"
    return out


BEND_GAP = 1.2       # where neighbours meet at a bend, the joint opens by this share of the whorl's rim radius (20 u at scale 1) per radian of bend


def _chain(ms):
    """colony.chain, but a joint opens a little where the body bends (a whorl's rim would cut the next whorl's scales
    on the inside of a sharp bend, which a low count makes when the members between have withered)."""
    out, at = [], [0.0, 0.0, 0.0]
    for i, (mid, part, role, s, th) in enumerate(ms):
        p = CO.load_part(part)
        d = (0.0, math.sin(th), -math.cos(th))
        if i:
            _, pp, _, ps, pth = ms[i - 1]
            dp = (0.0, math.sin(pth), -math.cos(pth))
            a = CO.load_part(pp)["rear"] * ps
            b = (p["front"] - p["nest"]) * s + BEND_GAP * 20.0 * ps * abs(th - pth)
            at = [at[c] + dp[c] * a + d[c] * b for c in range(3)]
        out.append({"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in at], "q": None, "s": round(s, 4), "chain": "spine", "u": 0.0})
    for i, st in enumerate(out):
        st["u"] = round(i / max(1, len(out) - 1), 4)
    return out


_SHIFT = {}


def _shift(c):
    """Where the whole chain is set down at c crystals. When a member withers, the ones behind it close up by its
    length: the colony is moved forward by HALF of that, so the front half steps back and the rear half steps forward
    by half a member each, and no survivor moves more than about half a station."""
    if c >= len(TOP):
        return (0.0, 0.0, 0.0)
    if c not in _SHIFT:
        hi, lo = {s["id"]: s["p"] for s in _raw(c + 1)}, _raw(c)
        gone = ORDER[len(TOP) - c - 1]
        k = [s["id"] for s in _raw(c + 1)].index(gone)
        behind = [s for s in lo if [m[0] for m in TOP].index(s["id"]) > [m[0] for m in TOP].index(gone)]
        d = [behind[0]["p"][i] - hi[behind[0]["id"]][i] for i in range(3)] if behind and k else [0.0, 0.0, 0.0]
        up = _shift(c + 1)
        _SHIFT[c] = tuple(up[i] - 0.5 * d[i] for i in range(3))
    return _SHIFT[c]


def layout(c):
    out, t = _raw(c), _shift(c)
    for st in out:
        st["p"] = [round(st["p"][i] + t[i], 2) for i in range(3)]
    return out


def motion(c, sts):
    front = sts[0]["p"][2] + CO.load_part(sts[0]["part"])["front"] * sts[0]["s"]
    tail = CO.tail_point(sts[-1])
    L = max(1.0, math.dist(sts[0]["p"], tail))
    out, run, prev = {}, 0.0, sts[0]["p"]
    for st in sts:
        run += math.dist(prev, st["p"])
        prev = st["p"]
        u = min(1.0, run / L)
        amp = MOTION["amplitude_tail"] * L * u ** MOTION["amplitude_pow"]
        slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": u / MOTION["wavelength"], "tilt": -math.atan(slope), "hinge": (1.0, 0.0, 0.0),
                         "sq": tuple(MOTION["scale_lift"])}
    return out


# What each crystal is made of (recipes.py). Mass leads (the armour IS the animal), Gold leads (the scales' colour,
# a pangolin's olive-bronze pushed to gold); Time second (the long tail that drives and curls), Ruby second (a red
# snout and red bands down the tail, like a ringed tail's pattern); the claws sting (Charge), in Jade.
EXPRESSES = ("Mass", "Gold")
RECIPE = [
    ({"part": "pangolin_snout"}, "Space", "Ruby"),               # the needle snout and its reaching tongue: Space, the red face
    ({"part": "pangolin_claw"}, "Charge", "Jade"),               # the hooked digging claws: Charge
    ({"part": "pangolin_tip"}, "Time", "Ruby"),                  # the dagger at the tail's end
    ({"id": "t[1-4]"}, "Mass", "Gold"),                          # the thick armoured root of the tail is still armour
    ({"id": "t(6|8|10|12|14)"}, "Time", "Ruby"),                 # red bands down the driving tail
    ({"role": "tail"}, "Time", "Gold"),
    ({"part": "pangolin_scale"}, "Mass", "Gold"),                # every body whorl: armour, gold
]
