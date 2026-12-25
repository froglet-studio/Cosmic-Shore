"""Lantern Cuttle (Big: 3 to 10 crystals): a broad oval shield ringed all round by a rippling fin skirt, a short crown
of eight thick arms, two longer club tentacles, and on each side of the neck a great lens crossed by a W.

THE REAL ANIMAL (Sepia officinalis, the common cuttlefish): a child draws a wide oval with a wavy frill all round it,
a bunch of short arms at one end and two big eyes. The mantle is broad and flattened round the cuttlebone; a narrow
fin runs down both sides and swims by travelling waves, so the animal hovers, creeps and turns on the spot without
its jet; the W-shaped pupil and the rippling "passing cloud" display on its back are its marks. Hunting, it shoots
out its two tentacles from pockets under the eyes and seizes prey with the clubs (Messenger 1968, Anim. Behav.
16:342).
THE HYPERSEA'S (exaggerated where it counts): the shield with its skirt is nearly as wide as it is long, and the skirt
meets round the nose, so from above the hem rings the whole shield, a scalloped halo that ripples. The lenses stand
out past the neck like lanterns. The skirt, the lenses, two of the arms and both clubs lie in ONE plane (the icon
plane, x), so the view from above shows the whole animal. It travels shield first (+z), arms trailing, as a
cuttlefish backs away on its fins. It must never be taken for the Kraken (a long squid with end fins): this one is
wide, oval and skirted, and its arms are short.

THE CREW: the shield is three bands cut from one outline (parts/cuttlefish_mantle.py: fore, mantle, aft), so it is one
oval with no step and the transverse seams fall where a cuttlefish shows its zebra bands; the brow (neck and lenses);
two crowns of four arms a quarter turn apart; two tentacles of a stalk and a club.

WHAT WITHERS (the c-th of KEEP joins at c crystals; it withers in the reverse order): the tentacles' stalks first (the
clubs draw in to the crown), then the clubs, then the second crown, the aft band, the brow and the nose. So at 3 it
is the shield's nose and middle with its skirt and four arms, at 2 the widest band and its arms: still a skirted oval
with a crown.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 2.4                         # every member's scale (chosen: the shield about 320 u long)
SPINE = [("fore", "cuttlefish_fore", "shield"), ("mantle", "cuttlefish_mantle", "shield"), ("aft", "cuttlefish_aft", "shield"),
         ("brow", "cuttlefish_brow", "brow")]
KEEP = ["fore", "crown_a", "aft", "brow", "mantle", "crown_b", "club_l", "club_r", "stalk_l", "stalk_r"]
CROWN_GAP = 7.0                 # crown_b stands this far (at scale 1) behind crown_a: a heart and its clearance apart
ROOT_X = 10.0                   # where each tentacle leaves the brow's rear ring, out from the axis (scale 1)
SPLAY = math.radians(14.0)      # each tentacle's way out from straight back, in the icon plane (chosen)

# How it swims (science; numbers from memory, not looked up, unless cited). A hovering cuttlefish drives itself with
# the fin: waves run along each fin from front to back, about one to two wavelengths on the fin at a time, at roughly
# 1 to 3 Hz (Sepia fin undulation; Kier 1989, Biol. Bull. 177:58 on the fin's musculature; the numbers from memory).
# The mantle barely moves; the arms lift and splay slowly; the clubs trail. Here: the skirt's own travelling wave is
# its hem's sway (parts/cuttlefish_mantle.py: 1.4 waves a band); the colony adds a slow heave of the arms and clubs
# out of the icon plane, growing toward the tips and running tailward, and a faint rise and fall of the shield.
MOTION = {"kind": "fin-wave", "frequency_hz": 1.2, "squeeze_share": 0.5, "shield_heave": 0.006, "arm_heave": 0.03,
          "club_heave": 0.05, "wavelength": 1.0,
          "formula": "shield: a = (0, shield_heave L, 0), lag 0; crowns and tentacles: a = (0, 2 k L u, 0), lag u / wavelength, tilt atan(k 2 pi / wavelength) about x; u = share behind the brow",
          "source": "Kier 1989, Biol. Bull. 177:58 (fin musculature); fin-wave frequency and counts from memory, not looked up; amplitudes chosen"}

COLONY = {"name": "Lantern Cuttle", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "spanish_dancer",
          "premise": "A cuttlefish of many crystals: a broad oval shield haloed by a rippling skirt, lantern lenses crossed by a W, a crown of eight arms and two striking clubs.",
          "science": "Hovering by travelling fin waves round a broad flattened mantle (Kier 1989); the W pupil; tentacle strike from the arm crown (Messenger 1968).",
          "motion": MOTION}


def _spine(have):
    return CO.chain([(i, p, r, S) for i, p, r in SPINE if i in have], lap=0.0, name="spine")


def layout(c):
    have = set(KEEP[:max(0, min(c, len(KEEP)))])
    sts = _spine(have)
    end = CO.tail_point(sts[-1]) if sts else [0.0, 0.0, 0.0]
    t = math.radians(22.5)
    back = CO.quat_facing((0.0, 0.0, 1.0), (math.cos(t), math.sin(t), 0.0))
    if "crown_a" in have:
        sts.append({"id": "crown_a", "part": "cuttlefish_arms", "role": "crown", "p": [0.0, 0.0, round(end[2], 2)], "q": back,
                    "s": S, "chain": "crown", "u": 0.0})
    if "crown_b" in have:
        t = math.radians(67.5)
        sts.append({"id": "crown_b", "part": "cuttlefish_arms", "role": "crown", "p": [0.0, 0.0, round(end[2] - CROWN_GAP * S, 2)],
                    "q": CO.quat_facing((0.0, 0.0, 1.0), (math.cos(t), math.sin(t), 0.0)), "s": S, "chain": "crown", "u": 1.0})
    for side, sx in (("l", -1.0), ("r", 1.0)):
        items = [(f"{k}_{side}", f"cuttlefish_{k}", "tentacle", S) for k in ("stalk", "club") if f"{k}_{side}" in have]
        if not items:
            continue
        d = (sx * math.sin(SPLAY), 0.0, -math.cos(SPLAY))
        start = (sx * ROOT_X * S, 0.0, end[2] - 2.0 * S)
        sts += CO.chain(items, start=start, back=d, side=(math.cos(SPLAY), 0.0, sx * math.sin(SPLAY)), name=f"tentacle_{side}")
    return sts


def motion(c, sts):
    L = max(1.0, CO.length_of("cuttlefish", c)) if sts else 1.0
    brow_z = min((CO.tail_point(s)[2] for s in sts if s["role"] in ("shield", "brow")), default=0.0)
    out = {}
    for st in sts:
        if st["role"] in ("shield", "brow"):
            out[st["id"]] = {"a": (0.0, MOTION["shield_heave"] * L, 0.0), "lag": 0.0}
            continue
        k = MOTION["arm_heave"] if st["role"] == "crown" else MOTION["club_heave"]
        u = min(1.0, max(0.0, (brow_z - st["p"][2]) / L))
        amp = k * L * u * 2.0
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": u / MOTION["wavelength"],
                         "tilt": -math.atan(k * 2 * math.pi / MOTION["wavelength"]) * 0.5, "hinge": (1.0, 0.0, 0.0)}
    # solved joint by joint: a club rides its stalk's tail. The stalk's tail moves A sin(phi) + R cos(splay) tilt cos(phi)
    # out of the plane (heave plus the swing of its tilt), so the club takes that sine's size and phase.
    by = {st["id"]: st for st in sts}
    for side in ("l", "r"):
        if f"club_{side}" in out and f"stalk_{side}" in out:
            m = out[f"stalk_{side}"]
            R = CO.load_part("cuttlefish_stalk")["rear"] * by[f"stalk_{side}"]["s"]
            A, B = m["a"][1], R * math.cos(SPLAY) * math.sin(m["tilt"])
            out[f"club_{side}"].update(a=(0.0, math.hypot(A, B), 0.0), lag=m["lag"] - math.atan2(B, A) / (2 * math.pi))
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
# Charge leads: the shield is the living display (the "passing cloud" of the cuttlefish's chromatophores that
# freezes prey, here a lantern of charge running round the skirt) and the clubs are the strike. Gold leads the domains:
# the lantern's light, the shield and the lenses.
EXPRESSES = ("Charge", "Gold")
RECIPE = [
    ({"id": "fore"}, "Charge", "Gold"),         # the nose of the display, where the skirt's halo closes
    ({"id": "mantle"}, "Charge", "Gold"),       # the widest band: the lantern itself
    ({"id": "aft"}, "Mass", "Gold"),            # the collar over the cuttlebone: the float and the armour
    ({"part": "cuttlefish_brow"}, "Time", "Gold"),   # the lenses: the watcher, the timing of the strike
    ({"id": "crown_a"}, "Charge", "Ruby"),      # the arms that seize
    ({"id": "crown_b"}, "Space", "Blue"),       # the arms that reach and splay
    ({"part": "cuttlefish_club"}, "Charge", "Jade"),  # the clubs: the strike and the stings
    ({"part": "cuttlefish_stalk"}, "Space", "Blue"),  # the stalks: reach
]
