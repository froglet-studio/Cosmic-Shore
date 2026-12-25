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

WHAT WITHERS: the hips first (10 -> 9), then the finger panels, then the arm panels, a pair at a time (one wing a step
ahead of the other); then the crest (5 -> 4), then the torso; the wingtips and the skull go last. A wing that has lost
panels CLOSES UP from the shoulder: the members it still has sit one after another from the root, each taking the scale
and sweep of its place in the chain, so a wing of one member is still a long pointed blade at the shoulder, and it
lies flat (a lone blade raised by the dihedral showed from the side as a fish's fin). The spine closes up the same way:
with no crest the torso sits right behind the skull, and with no torso the shoulders sit SHOULDER behind the skull.
At 5 crystals it is the crested head, the small body and two pointed wings; at 4 the beaked head on a small body
between two flat pointed skin wings; at 3 the beaked head on two pointed wings; at 2 the head and one wing.
(Low counts reworked 2026-12-25, round 2: the blind judges named the old 4, the crested head on two wings with no body,
"flying fish", "swallow" and "swift": with nothing behind it, the crest's two blades read as a forked tail; it now
joins only once the body is there to sit behind it, as at 10, where it was named. The body at 10 is unchanged,
station for station.)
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
NECK = 30.0                           # how much further back the spine starts while the crest is gone (u; chosen: a short neck)
SHOULDER = -110.0                      # where the wings' roots sit (z) while the torso is gone: the wings close up on the head (chosen)
DIHEDRAL = 6.0                        # degrees each wing rises outward at rest (chosen: a shallow V from ahead)
LONE_DIHEDRAL = 0.0                   # a wing of one member lies flat (chosen: from the side it is a line, not a fin)

ORDER = ["skull", "tipr", "tipl", "torso", "crest", "armr", "arml", "fingr", "fingl", "hip"]     # the c-th id joins at c crystals
WING = ("arm", "fing", "tip")             # a wing's members, root to point: the members it HAS close up from the root out


def _lift(v, dihedral=DIHEDRAL):
    """A way in the flat wing plane, raised by `dihedral` degrees as it goes out (either wing)."""
    c, s = math.cos(math.radians(dihedral)), math.sin(math.radians(dihedral))
    return [v[0] * c, abs(v[0]) * s + v[1], v[2]]


def _full(have=None):
    """The stations of every member in `have` (all of them when None). A wing closes up from the root: the members it
    still has sit one after another from the shoulder out, each at its own scale and its own sweep, so a wing that has
    lost its arm and finger panels is still a swept point at the shoulder (the low counts keep the wing's shape)."""
    have = set(ORDER) if have is None else set(have)
    head = {"id": "skull", "part": "pterosaur_skull", "role": "head", "p": [0.0, 0.0, 0.0], "q": CO.quat_facing((0.0, 0.0, -1.0)),
            "s": HEAD, "chain": "spine", "u": 0.0}
    items = [("crest", "pterosaur_crest", "head", HEAD), ("torso", "pterosaur_torso", "body", BODY),
             ("hip", "pterosaur_hip", "tail", BODY)]
    neck = 0.0 if "crest" in have else NECK                  # with no crest the torso sits NECK behind where it began
    spine = CO.chain([it for it in items if it[0] in have], start=(0.0, 0.0, -NAPE - neck), name="spine") \
        if any(it[0] in have for it in items) else []         # the spine closes up on the skull as members wither
    torso = next((st for st in spine if st["id"] == "torso"), None)
    out = [head] + spine if "skull" in have else spine
    s_arm = (ROOT_B - ROOT_F) * BODY / (2 * R_P)                  # the arm panel's front is as wide as the root's outer edge
    for sign, sd in ((1, "r"), (-1, "l")):
        root = [sign * ROOT_W * BODY, 0.0, (torso["p"][2] - 0.5 * (ROOT_F + ROOT_B) * BODY) if torso else SHOULDER]
        parts = ["pterosaur_wing", "pterosaur_wing", "pterosaur_wingtip"]
        mine = [k for k in range(3) if f"{WING[k]}{sd}" in have]
        if not mine:
            continue
        dih = LONE_DIHEDRAL if len(mine) == 1 else DIHEDRAL
        dirs = [_lift([sign * math.cos(math.radians(a)), 0.0, -math.sin(math.radians(a))], dih) for a in SWEEP]
        items = [(f"{WING[k]}{sd}", parts[k], "limb", round(s_arm * TAPER ** i, 4)) for i, k in enumerate(mine)]
        out += CO.chain(items, start=root, back=lambda i, d=dirs: d[i], side=(0.0, 0.0, 1.0), name=f"wing{sd}",
                        first_at_start=False)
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
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in _full(ORDER[:c])]


def _axis(st):
    m = CO.quat_matrix(st["q"])
    return [m[0][2], m[1][2], m[2][2]]


def _ride(a, lag, tilt, hinge, r):
    """The heave (amplitude, lag) a point r from a moving station's crystal makes (as the Luna moth's)."""
    k = tilt * CO._cross(hinge, r)[1]
    return math.hypot(a, k), lag - math.atan2(k, a) / (2 * math.pi)


def _solve(sts):
    out = {}
    w = MOTION["wings"]
    by = {st["id"]: st for st in sts}
    for sd in "rl":
        prev = None
        for key in WING:
            x = by.get(key + sd)
            if x is None:
                continue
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
        if key in by:
            out[key] = {"a": (0.0, MOTION["body"]["heave"], 0.0), "lag": 0.5, "tilt": 0.0, "hinge": (1.0, 0.0, 0.0)}
    return out


MOVES = _solve(FULL)


def motion(c, sts):
    return _solve(sts)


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
