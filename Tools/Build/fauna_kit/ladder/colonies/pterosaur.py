"""Meridian Pterosaur (Big: 3 to 10 crystals): an enormous crested head (a spear of a beak in front, a great swept
crest behind), a small body, and two vast skin wings, each stretched out along one long finger to a far point.

THE REAL ANIMAL: Pteranodon longiceps, a Late Cretaceous pterosaur of the Western Interior Seaway: a wingspan of about
6 to 7 m on a body far smaller, a long toothless pointed beak, a bony crest sweeping back from the skull, and wings of
skin (the brachiopatagium) stretched from the body and hind limb out along the arm to the tip of one enormously long
fourth finger (Bennett 2001, Palaeontographica A 260:1; Witton 2013, Pterosaurs, Princeton; figures from memory, not
looked up). A child draws: a long pointed beak with a crest swept back, two long pointed wings, a little body.
THE HYPERSEA'S: one member a crystal, 10 at the top, the whole icon in ONE plane (the wings') with the head on its
axis: the skull and beak (set facing the tail so the beak can carry the sting), the crest and neck, the torso with
the roots of the wings, the hips (slim hind limbs holding the trailing edge, a short tail), and each wing a chain of
three: the arm panel, the finger panel and the long pointed tip. Every panel is TAPER times the one inside it and
narrows by TAPER along itself, so each rim runs on as one straight edge; the chain turns back at the wrist (the
leading edge's kink) and further at the tip. With no up, the crest stands on both faces (N = 2), square to the wings.
DELIBERATELY BONKERS (exaggerated in the right places): the head (beak and crest) is longer than the body three times
over, the crest blades reach twice the skull's depth, and the wingtips are drawn out into spear-points that answer
the beak. Deliberately small: the body.
CELESTIAL NAME: the Meridian, the line the sun crosses at noon: it flies by the slow, even beat of a Time creature.

WHAT WITHERS: the hips first (10 -> 9), then the wingtips, then the finger panels, then the arm panels, a pair at a
time from the outside in (one wing a step ahead of the other between pairs); then the torso and its wing roots; the
crest is the last thing the skull loses. At 3 it is head, crest and body with the skin of its wing roots; at 2 the
crested head alone: a spear in front and a swept blade behind, the one thing every child draws.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

HEAD = 3.0                            # the skull's and the crest's scale
BODY = 2.0                            # the torso's and the hips' scale (small: the body is the least of it)
NAPE = 20.0                           # how far behind the skull's crystal the crest's crystal sits (u)
PANEL = CO.load_part("pterosaur_wing")
L_P, R_P, TAPER = PANEL["rear"], 30.0, 0.62          # a panel's length, half-chord at its front (scale 1), and taper (parts/pterosaur_wing.py)
TORSO = CO.load_part("pterosaur_torso")
ROOT_W, ROOT_F, ROOT_B = 18.0, 6.0, 66.0             # the torso's wing root: its reach, and its outer edge's front and back (parts/pterosaur_torso.py)
SWEEP = (-8.0, 24.0, 40.0)            # degrees each wing member's bone turns back from straight out: arm, finger, tip (the wrist's kink)
DIHEDRAL = 6.0                        # degrees each wing rises outward at rest (chosen: a shallow V from ahead)

ORDER = ["skull", "crest", "torso", "armr", "arml", "fingr", "fingl", "tipr", "tipl", "hip"]     # the c-th id joins at c crystals


def _lift(v):
    """A way in the flat wing plane, raised by DIHEDRAL as it goes out (either wing)."""
    c, s = math.cos(math.radians(DIHEDRAL)), math.sin(math.radians(DIHEDRAL))
    return [v[0] * c, abs(v[0]) * s + v[1], v[2]]


def _full():
    head = {"id": "skull", "part": "pterosaur_skull", "role": "head", "p": [0.0, 0.0, 0.0], "q": CO.quat_facing((0.0, 0.0, -1.0)),
            "s": HEAD, "chain": "spine", "u": 0.0}
    spine = CO.chain([("crest", "pterosaur_crest", "head", HEAD), ("torso", "pterosaur_torso", "body", BODY),
                      ("hip", "pterosaur_hip", "tail", BODY)], start=(0.0, 0.0, -NAPE), name="spine")
    out = [head] + spine
    torso = next(st for st in spine if st["id"] == "torso")
    s_arm = (ROOT_B - ROOT_F) * BODY / (2 * R_P)                  # the arm panel's front is as wide as the root's outer edge
    for sign, sd in ((1, "r"), (-1, "l")):
        root = [sign * ROOT_W * BODY, 0.0, torso["p"][2] - 0.5 * (ROOT_F + ROOT_B) * BODY]
        dirs = [_lift([sign * math.cos(math.radians(a)), 0.0, -math.sin(math.radians(a))]) for a in SWEEP]
        items = [(f"arm{sd}", "pterosaur_wing", "limb", round(s_arm, 4)), (f"fing{sd}", "pterosaur_wing", "limb", round(s_arm * TAPER, 4)),
                 (f"tip{sd}", "pterosaur_wingtip", "limb", round(s_arm * TAPER ** 2, 4))]
        out += CO.chain(items, start=root, back=lambda i, d=dirs: d[i], side=(0.0, 0.0, 1.0), name=f"wing{sd}", first_at_start=False)
    return out


FULL = _full()
BY_ID = {st["id"]: st for st in FULL}
assert set(ORDER) == set(BY_ID), sorted(set(ORDER) ^ set(BY_ID))

# How it flies (science). Large pterosaurs launched quadrupedally and flew by flapping and soaring: the wing beat
# about the shoulder, the downstroke the power stroke, the tip travelling furthest; the biggest soared on thermals and
# sea breezes between bouts of slow, deep beats (Habib 2008, Zitteliana B 28:159 on the launch; Witton and Habib 2010,
# PLoS ONE 5:e13982 on flight in giant pterosaurs; figures from memory, not looked up). A bird of 6 to 7 m span would
# beat at roughly 1.5 to 2 Hz (from memory, not looked up); a pterosaur the size of a cell beats at 0.3 Hz (chosen):
# the slow deep beat, the Meridian's even clock.
# The formula gives one station ONE sine wave with its tilt a quarter cycle from its heave, so a rigid flap about the
# shoulder cannot be drawn: each panel turns by flap_rad about its own crystal, and the next panel's crystal rides the
# one before's tail point (solved joint by joint, as the Luna moth), so the beat runs OUT along each wing as a wave,
# the tip a little behind the arm: a deep, rolling stroke. The head and body heave a little against the wings.
MOTION = {"kind": "flap", "frequency_hz": 0.3, "squeeze_share": 0.4,
          "wings": {"chains": "wing*", "flap_rad": 0.32,
                    "formula": "every panel turns by flap_rad cos(2 pi x) about the line square to its bone in the wing's plane; the arm "
                               "panel's crystal sits at the shoulder and does not heave; each panel after it heaves and lags so its crystal "
                               "rides the tail point of the panel before (solved): a deep beat that runs out to the tip"},
          "body": {"heave": 6.0, "formula": "the head, crest, torso and hips heave 6 u in y half a cycle from the downstroke (chosen)"},
          "source": "Witton and Habib 2010, PLoS ONE 5:e13982 (flapping and soaring in giant pterosaurs); the beat rate chosen; amplitudes chosen"}

COLONY = {"name": "Meridian Pterosaur", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "rhamphorhynchus",
          "premise": "A pterosaur of many crystals: an enormous crested head, a spear of a beak and a great swept crest, on a small body "
                     "between two vast skin wings, each stretched out along one long finger to a far point. It keeps time with slow, deep beats.",
          "science": "Wings of skin stretched along one long fourth finger; flapping and soaring flight in giant pterosaurs (Witton and Habib 2010).",
          "motion": MOTION}


def layout(c):
    have = set(ORDER[:c])
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in FULL if st["id"] in have]


def _axis(st):
    m = CO.quat_matrix(st["q"])
    return [m[0][2], m[1][2], m[2][2]]


def _ride(a, lag, tilt, hinge, r):
    """The heave (amplitude, lag) a point r from a moving station's crystal makes (as the Luna moth's)."""
    k = tilt * CO._cross(hinge, r)[1]
    return math.hypot(a, k), lag - math.atan2(k, a) / (2 * math.pi)


def _solve():
    out = {}
    w = MOTION["wings"]
    for sd in "rl":
        prev = None
        for key in ("arm", "fing", "tip"):
            x = BY_ID[key + sd]
            out_dir = [-v for v in _axis(x)]
            hinge = CO._unit(CO._cross(out_dir, (0.0, 1.0, 0.0)))
            if prev is None:
                amp, lag = 0.0, 0.0
            else:
                pm = out[prev["id"]]
                amp, lag = _ride(pm["a"][1], pm["lag"], pm["tilt"], pm["hinge"], [CO.tail_point(prev)[c] - prev["p"][c] for c in range(3)])
            out[x["id"]] = {"a": (0.0, amp, 0.0), "lag": lag, "tilt": -w["flap_rad"], "hinge": hinge}
            prev = x
    for key in ("skull", "crest", "torso", "hip"):
        out[key] = {"a": (0.0, MOTION["body"]["heave"], 0.0), "lag": 0.5, "tilt": 0.0, "hinge": (1.0, 0.0, 0.0)}
    return out


MOVES = _solve()


def motion(c, sts):
    return {st["id"]: MOVES[st["id"]] for st in sts if st["id"] in MOVES}


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Time", "Jade")
RECIPE = [
    ({"part": "pterosaur_skull"}, "Charge", "Gold"),     # the spear and its sting: the strike
    ({"part": "pterosaur_crest"}, "Space", "Ruby"),      # the great crest: reach, painted red as the reconstructions paint it
    ({"part": "pterosaur_torso"}, "Mass", "Jade"),       # the small strong body
    ({"part": "pterosaur_wingtip"}, "Time", "Blue"),     # the far points of the beat, sky blue
    ({"part": "pterosaur_wing"}, "Time", "Jade"),        # the vast skin wings: the slow deep beat that keeps its time
    ({"part": "pterosaur_hip"}, "Time", "Gold"),         # the hind limbs and tail, trailing the beat
]
