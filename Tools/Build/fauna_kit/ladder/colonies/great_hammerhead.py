"""Great Hammerhead (Big: 3 to 10 crystals): a hammer far wider than the body, two sickle pectorals, a tall sickle
dorsal sail, a tapering trunk and a crescent tail.

THE REAL ANIMAL (Sphyrna mokarran): a child draws a T: a wide bar for a head on a long body, a tall triangle on the
back and a forked tail. The cephalofoil carries the ampullae of Lorenzini that find prey by its electric field
(Kajiura and Holland 2002, J. Exp. Biol. 205:3609); the very tall first dorsal is a lift surface, the shark swimming
rolled up to 75 degrees on its side (Payne et al. 2016, Nature Communications 7:12289).
THE HYPERSEA'S: the hammer, the pectorals and the crescent lie in ONE plane (the icon plane), so one view shows the
whole T-headed shark (the lesson of the small Hammerhead's ROUND 6); the dorsal sail and its mirror stand at right
angles to it. Exaggerated in the right place (Garrett 2026-12-13): the hammer is wider than the trunk is long at three
crystals. The Big colony is the small Hammerhead rung grown: at one crystal it is a hammer alone, and becomes the
20-prism Hammerhead.

WHAT WITHERS: the trunk goes first, from its rear segment forward; then the tail stock; then the sail; the shoulders
(gills and pectorals) go after the sail, because they lie in the icon plane with the hammer and the crescent. The
crescent (with the stings) is the last thing the hammer loses. So at 3 crystals it is hammer, sickle pectorals and
crescent: the whole small Hammerhead icon in one plane, the T-headed shark seen from above.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

TRUNK = [2.5, 2.35, 2.15, 1.9, 1.6]     # each trunk segment's own scale, by its place: deepest behind the sail, tapering
SCALE = {"hammer": 2.5, "pec": 2.6, "dorsal": 2.6}
PED = 1.05                               # the stock's scale over the member ahead of it
TAIL = (2.0, 0.1)                        # the crescent: 2.0 and 0.1 a crystal

# How it swims (science, numbers from memory, not looked up unless cited). Sharks swim carangiform: the rear half of
# the body carries a travelling wave of growing amplitude, the tail beating side to side; cruising fish of many kinds
# hold a Strouhal number St = f A / U of 0.2 to 0.4 (Taylor, Nudds and Thomas 2003, Nature 425:707). With A = 0.2 L
# peak to peak at the tail, a cruise of U = 0.6 L per second (chosen) and St = 0.3, f = 0.9 Hz. Wavelength about one
# body (carangiform, from memory). The beat lies across the icon plane (the member's own y), the hammer swinging the
# other way a little (the head yaw that sweeps the foil, Kajiura and Holland 2002).
MOTION = {"kind": "wave", "squeeze_share": 0.25, "plane": "across the icon plane (the member's own y)", "strouhal": 0.3, "amplitude_tail": 0.1,
          "amplitude_pow": 2.2, "frequency_hz": 0.9, "cruise_lengths_per_s": 0.6, "wavelength": 1.0, "head_yaw": 0.02,
          "formula": "y(u, t) = L (amplitude_tail u^2.2 - head_yaw (1 - u)^3) sin(2 pi (u / wavelength - frequency_hz t)), u = share along the spine",
          "source": "Taylor, Nudds and Thomas 2003, Nature 425:707 (Strouhal 0.2-0.4); Kajiura and Holland 2002, J. Exp. Biol. 205:3609 (head yaw)"}

COLONY = {"name": "Great Hammerhead", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "hammerhead",
          "premise": "A great hammerhead of many crystals: a hammer wider than its body lined with electrosense, a tall sickle sail, and the crescent that drives it.",
          "science": "Carangiform travelling wave at Strouhal 0.3 (Taylor et al. 2003); electrosensing cephalofoil (Kajiura and Holland 2002); rolled gliding on the tall dorsal (Payne et al. 2016).",
          "motion": MOTION}

ORDER = ["hammer", "tail", "pec", "dorsal", "ped", "trunk1", "trunk2", "trunk3", "trunk4", "trunk5"]     # the c-th id joins at c crystals


def members(c):
    """Which members a hammerhead of c crystals has, head first: (id, part, role, scale)."""
    have = set(ORDER[:c])
    out = [("hammer", "great_hammerhead_hammer", "head", SCALE["hammer"])]
    if "pec" in have:
        out.append(("pec", "great_hammerhead_pec", "body", SCALE["pec"]))
    if "dorsal" in have:
        out.append(("dorsal", "great_hammerhead_dorsal", "body", SCALE["dorsal"]))
    for i in range(5):
        if f"trunk{i + 1}" in have:
            out.append((f"trunk{i + 1}", "great_hammerhead_trunk", "body", TRUNK[i]))
    if "ped" in have:
        out.append(("ped", "great_hammerhead_ped", "body", round(min(out[-1][3], 2.3) * PED, 3)))
    if "tail" in have:
        out.append(("tail", "great_hammerhead_tail", "tail", round(TAIL[0] + TAIL[1] * c, 3)))
    return out


def layout(c):
    return CO.chain(members(c), lap=0.0, name="spine")


def motion(c, sts):
    """Each station's share of the stroke (colony.MOTION_FORMULA): heave across the icon plane growing with u^2.2 toward
    the tail, a small opposite yaw at the head, the wave running tailward; and the pitch that keeps each member on the wave."""
    front = sts[0]["p"][2] + CO.load_part(sts[0]["part"])["front"] * sts[0]["s"]
    L = max(1.0, front - CO.tail_point(sts[-1])[2])
    out = {}
    for st in sts:
        part = CO.load_part(st["part"])
        u = min(1.0, (front - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L)
        amp = L * (MOTION["amplitude_tail"] * u ** MOTION["amplitude_pow"] - MOTION["head_yaw"] * (1 - u) ** 3)
        slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": u / MOTION["wavelength"], "tilt": -math.atan(slope), "hinge": (1.0, 0.0, 0.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Charge", "Blue")
RECIPE = [
    ({"part": "great_hammerhead_hammer"}, "Charge", "Gold"),   # the electrosensing hammer: Charge, true science; Gold, the hunter's crown
    ({"part": "great_hammerhead_pec"}, "Space", "Blue"),       # the pectorals: the wide trim surfaces
    ({"part": "great_hammerhead_dorsal"}, "Space", "Blue"),    # the sail it glides rolled on: Space, reach
    ({"id": "trunk[123]"}, "Charge", "Blue"),                  # the fore trunk, lined with the lateral line: Charge
    ({"part": "great_hammerhead_trunk"}, "Mass", "Blue"),      # the rear trunk: bulk
    ({"part": "great_hammerhead_ped"}, "Time", "Blue"),        # the stock and the crescent are the beat: Time
    ({"part": "great_hammerhead_tail"}, "Time", "Jade"),
]
