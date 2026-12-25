"""Halo Angel (Big: 3 to 10 crystals): a sea angel of the HyperSea: a clear teardrop body with a round head, two
great round wings rowing at its neck, a crown of hooked feeding cones and two horns at its front, and its viscera
glowing inside.

THE REAL ANIMAL (Clione limacina, the sea angel): a shell-less pteropod snail of cold seas, 2 to 4 cm long. A child
draws: a little teardrop "angel" with a round head and two wings at its shoulders. The body is clear and the gut shows
through orange-red; the foot is two wing-like parapodia it rows in a figure of eight; two pairs of small tentacles sit
on the head, and when it strikes its one prey (the shelled pteropod Limacina) three pairs of hooked buccal cones shoot
out of its mouth (Satterlie and Spencer 1985, J. Exp. Biol. 116:205; Conover and Lalli 1972; from memory, not looked
up).
THE HYPERSEA'S: the whole icon lies in ONE plane (the icon plane, x-z): the body's widest line, both wings and their
tips, the horns. The body is one member (head, neck and teardrop in one closed skin; the ladder's lesson for a soft
animal), drawn on to a candle-flame point by the tail. EXAGGERATED: the wings span nearly the body's length and end
in broad round paddles; the head is larger than the animal's; the feeding cones are held open as a small six-pointed
crown. DELIBERATELY BONKERS: the sting at the tail's point, the cones always open, and its size (a fifth of a cell).

WHAT WITHERS: the glowing gut first (the colony's inside), then the horns, the wingtips, the tail and the crown; the
wings are the last thing the body loses. So at 3 crystals it is head, neck, teardrop and two round wings: the whole
child's sea angel, and at 1 a little sea angel (the body member carries two wing buds). Below its tier it becomes
the Glaucus (specs/glaucus.py), the blue dragon sea slug: the nearest relative in the kit, a floating sea slug as
Clione is a swimming one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S_BODY, S_WING, S_TIP, S_TAIL, S_CROWN, S_HORN, S_GUT = 2.9, 2.4, 2.4, 1.6, 1.1, 1.1, 2.0     # scales by place (chosen; crown and horns
# small so the front reads as a sea angel's head, not an insect's antennae and mandibles)
HEAD_FRONT = 30.0          # how far the head leads the body's crystal (parts/sea_angel_body.py FLANK, scale 1)
WING_ROOT = (10.6, -10.0)  # the wing's crystal: out from the travel axis and along it, body units (at the neck, just behind the
                           # head, over the bud; -9 or nearer puts a wing prism through the bud's)
SWEEP = 0.0                # degrees each wing sweeps back from straight out (chosen: 0, straight out from the neck; swept
                           # back, the wings read as an insect's)
TIP_AT = 44.0              # the tip's crystal, along the wing, scale 1: the cap closes over the wing's own round end so the
                           # two read as ONE broad paddle (at 64.5 they read as two lobes, an insect's fore and hind wing;
                           # 48 puts a tip prism through a wing prism)
TAIL_AT = -94.0            # the tail's crystal along the travel axis, body units: sunk in the body's taper, slim (S_TAIL), so
                           # it sharpens the teardrop's own point instead of adding a wasp's abdomen
HORN_AT = (8.8, 24.8)      # the horn's crystal (out, along), body units: inside the head's skin, near its crown
HORN_ANG = 22.0            # degrees each horn turns out from straight ahead (chosen)
DIHEDRAL = 0.0            # degrees each wing rises out of the icon plane (0: the whole icon in one plane; 16 muddled the side view)
GUT_AT = -48.0             # the gut's crystal along the travel axis, body units: a small glow in the teardrop's widest part

ORDER = ["body", "wingr", "wingl", "crown", "tail", "tipr", "tipl", "hornr", "hornl", "gut"]   # the c-th id joins at c crystals


def _flat(st_id, part, role, p, fwd, side, s, chain, u=0.0):
    return {"id": st_id, "part": part, "role": role, "p": [round(v, 2) for v in p], "q": CO.quat_facing(fwd, side),
            "s": s, "chain": chain, "u": u}


def _full():
    out = [_flat("body", "sea_angel_body", "body", (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), S_BODY, "body", 0.0)]
    out.append(_flat("crown", "sea_angel_crown", "head", (0.0, 0.0, HEAD_FRONT * S_BODY + 3.0), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0),
                     S_CROWN, "body", 0.0))
    out.append(_flat("gut", "sea_angel_gut", "body", (0.0, 0.0, GUT_AT * S_BODY), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), S_GUT, "body", 0.5))
    out.append(_flat("tail", "sea_angel_tail", "tail", (0.0, 0.0, TAIL_AT * S_BODY), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), S_TAIL, "body", 1.0))
    for sign, sd in ((1, "r"), (-1, "l")):
        a = math.radians(SWEEP)
        e = math.radians(DIHEDRAL)
        d = [sign * math.cos(a) * math.cos(e), math.sin(e), -math.sin(a) * math.cos(e)]   # out along the wing
        side = [math.sin(a), 0.0, math.cos(a)]                       # the wing's own x: in the icon plane, across the wing
        root = [sign * WING_ROOT[0] * S_BODY, 0.0, WING_ROOT[1] * S_BODY]
        out.append(_flat("wing" + sd, "sea_angel_wing", "limb", root, [-c for c in d], side, S_WING, "wing" + sd, 0.0))
        tip = [root[c] + d[c] * TIP_AT * S_WING for c in range(3)]
        out.append(_flat("tip" + sd, "sea_angel_tip", "limb", tip, [-c for c in d], side, S_TIP, "wing" + sd, 1.0))
        h = math.radians(HORN_ANG)
        hd = [sign * math.sin(h), 0.0, math.cos(h)]                  # out and ahead
        hside = [math.cos(h) * sign, 0.0, -math.sin(h)]
        out.append(_flat("horn" + sd, "sea_angel_horn", "limb", (sign * HORN_AT[0] * S_BODY, 0.0, HORN_AT[1] * S_BODY), [-c for c in hd], hside,
                         S_HORN, "horn" + sd, 0.0))
    return out


FULL = _full()
BY_ID = {st["id"]: st for st in FULL}
assert set(ORDER) == set(BY_ID) and len(ORDER) == 10

# How it moves (science). Clione rows both parapodia together, dorsal then ventral, each wing twisting so that both
# strokes push (a figure of eight: a lift-based "flight" through the water); slow swimming is about 1 to 2 beats a
# second and the fast escape up to 4 or 5 (Satterlie and Spencer 1985, J. Exp. Biol. 116:205; Satterlie 1993; the
# numbers from memory, not looked up). A colony a fifth of a cell long beats at 0.7 Hz (chosen). Each wing (and its tip)
# turns as ONE rigid paddle about a hinge along the travel axis through its root (tilt in step with heave, tilt_lag =
# lag + 0.25), both wings together; the body recoils a little against the stroke and the tail trails it, pitching a
# quarter cycle late. Limits: one sine a station, so the wing cannot twist about its own length for the figure of eight
# (the twist that makes both strokes push is not shown); and the heave is a straight sine, so the tip's crystal, 230 u
# out, stands about 12 u proud of its arc at the ends of a stroke at flap_rad 0.32 (0.45 opened a visible gap between
# wing and tip, so the stroke is shallower than the animal's).
MOTION = {"kind": "flap", "frequency_hz": 0.7, "squeeze_share": 0.5,
          "wings": {"flap_rad": 0.32, "formula": "every wing and tip: tilt flap_rad about (0, 0, side) through the wing's root, "
                                                  "tilt_lag = lag + 0.25; heave a = flap_rad (axis x (p - root)) + the body's heave: a rigid row"},
          "body_heave": 8.0,
          "tail": {"pitch_rad": 0.1, "lag": 0.25},
          "source": "Satterlie and Spencer 1985, J. Exp. Biol. 116:205 (Clione swims by rowing both parapodia, 1-2 Hz slow); numbers from "
                    "memory, not looked up; 0.7 Hz, flap_rad, body_heave and the tail's pitch chosen"}

COLONY = {"name": "Halo Angel", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "glaucus",
          "premise": "A sea angel of the HyperSea: a clear teardrop with a round head, two great round wings rowing at its neck, a crown "
                     "of hooked feeding cones and horns at its front, its heart glowing inside.",
          "science": "Clione rows two wing-like parapodia in a figure of eight, 1-2 Hz when slow (Satterlie and Spencer 1985, J. Exp. Biol. "
                     "116:205); it hunts with everted hooked buccal cones (from memory, not looked up).",
          "motion": MOTION}


def layout(c):
    have = set(ORDER[:c])
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in FULL if st["id"] in have]


def _solve():
    out, w = {}, MOTION["wings"]
    body = -MOTION["body_heave"]
    for st in FULL:
        if st["chain"].startswith("wing"):
            sg = 1 if st["id"].endswith("r") else -1
            h = [0.0, 0.0, float(sg)]
            root = [sg * WING_ROOT[0] * S_BODY, 0.0, WING_ROOT[1] * S_BODY]
            off = [st["p"][c] - root[c] for c in range(3)]
            mv = CO._cross(h, off)
            out[st["id"]] = {"a": (w["flap_rad"] * mv[0], w["flap_rad"] * mv[1] + body, w["flap_rad"] * mv[2]), "lag": 0.0,
                             "tilt": w["flap_rad"], "tilt_lag": 0.25, "hinge": h}
        elif st["id"] == "tail":
            out[st["id"]] = {"a": (0.0, body, 0.0), "lag": 0.0, "tilt": MOTION["tail"]["pitch_rad"], "tilt_lag": MOTION["tail"]["lag"],
                             "hinge": (1.0, 0.0, 0.0)}
        else:
            out[st["id"]] = {"a": (0.0, body, 0.0), "lag": 0.0}
    return out


MOVES = _solve()


def motion(c, sts):
    return {st["id"]: MOVES[st["id"]] for st in sts if st["id"] in MOVES}


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Space", "Blue")
RECIPE = [
    ({"part": "sea_angel_wing"}, "Space", "Blue"),     # the wings: reach, the stroke that carries it through open water
    ({"part": "sea_angel_tip"}, "Space", "Blue"),
    ({"part": "sea_angel_body"}, "Mass", "Jade"),      # the clear body, head and wing buds: the bulk that holds the heart
    ({"part": "sea_angel_crown"}, "Charge", "Gold"),   # the feeding cones: the strike
    ({"part": "sea_angel_horn"}, "Charge", "Jade"),    # the horns that feel for prey
    ({"part": "sea_angel_tail"}, "Time", "Blue"),      # the trailing point and its sting: the beat's wake
    ({"part": "sea_angel_gut"}, "Mass", "Ruby"),       # the glowing viscera
]
