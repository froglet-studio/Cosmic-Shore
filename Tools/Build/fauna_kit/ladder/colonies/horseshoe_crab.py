"""Horseshoe crab (Big: 3 to 10 crystals): a great smooth horseshoe dome, its two arms drawn back into genal spines,
a hinged spiny abdomen with a book of gills on each face, and a long proud spike of a telson.

THE REAL ANIMAL: Limulus polyphemus: a prosoma (a smooth horseshoe shield, as wide as the animal is long without
its tail), a hexagonal opisthosoma hinged behind it with six movable marginal spines a side, five pairs of book
gills under it, and the telson: a long three-edged spike about as long as the shield (Shuster, Barlow and Brockmann
2003, The American Horseshoe Crab, Harvard UP). A child draws: a big U-shaped helmet, a spiky plate behind it, and
a long straight tail like a stick.
THE HYPERSEA'S: what makes the silhouette is pushed: the dome is wider (a full lens of armour with its two horns as
their own crystals, their genal spines half again the real length), the abdomen hinges twice where the real one
hinges once and bristles with raked spines, and the telson is longer than the shield and abdomen together, in three
lengths, the last carrying the colony's one sting. With no up, dome and gills are the same on both faces.

WHAT WITHERS (ORDER): the gill books first (they are hidden detail), then the rear abdomen plate, then the middle of
the telson, then the horns one by one, then the telson's first length, then the abdomen. The dome and the telson's
point are the last two: at 3 a dome, a spiked plate and a long spike; at 2 a dome trailing a spike (still a
horseshoe crab, the hurt_to + 1 body); at 1 the dome alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

DOME = 5.0                                   # the dome's scale (chosen): 260 u across
SPINE = [("abd1", "horseshoe_crab_abdomen", "body", 4.6), ("abd2", "horseshoe_crab_abdomen", "body", 3.3),
         ("spike1", "horseshoe_crab_spike", "tail", 4.4), ("spike2", "horseshoe_crab_spike", "tail", 3.6),
         ("tip", "horseshoe_crab_tip", "tail", 3.3)]          # each member's scale by its PLACE
HORN = 4.2                                   # each horn's scale (chosen)
HORN_AT = (18.5, -17.0)                      # a horn's crystal in the dome's own units: (out from the axis, along z)
HORN_RAKE = 9.0                             # degrees a horn is turned out from straight back (chosen)
GILL = 3.0                                   # a gill book's scale (chosen)
GILL_LIFT = 5.6                              # how far off the abdomen's middle plane a book hangs, in the abdomen's own units
ORDER = ["gill2", "gill1", "abd2", "spike2", "horn2", "horn1", "spike1", "abd1", "tip"]     # withers first to last; "dome" never

# How it moves (science, and what is chosen). Limulus swims upside down, propelled by its book gills (and the legs),
# which beat front pair to back as a metachronal wave; the telson trails and steers, and it is the lever that turns
# the animal right side up when it lands on its back (Shuster et al. 2003; Lockwood 1870, Am. Nat. 4:257, on the
# righting). The gill beat is about one stroke a second (from memory, not looked up), so frequency_hz = 1.0. Chosen:
# the books heave 0.18 of their span across the body, the hind book a quarter cycle behind the front one; the
# abdomen's two plates pitch on their hinges a few degrees with the stroke; the telson swings side to side
# (steering) as a slow wave down its three lengths, each length's tilt solved from its heave so its joints stay shut.
MOTION = {"kind": "metachronal", "frequency_hz": 1.0, "squeeze_share": 0.4, "gill_heave": 0.18, "gill_lag": 0.25,
          "hinge_pitch_deg": 4.0, "telson_swing": 0.05, "telson_wavelength": 2.4,
          "formula": "gill book i: a = gill_heave * span along y (its own face's normal), lag = i * gill_lag; abdomen plate j: "
                     "tilt = hinge_pitch about x, lag 0.1 j; telson length u in 0..1 down the spike: a = telson_swing * L * u^1.5 along x, "
                     "lag = u / telson_wavelength, tilt = atan(slope) about y",
          "source": "Shuster, Barlow and Brockmann 2003, The American Horseshoe Crab (Harvard UP); Lockwood 1870, The horse foot crab, Am. Nat. 4:257"}

COLONY = {"name": "Horseshoe crab", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "small fauna (a dome alone)",
          "premise": "A living helmet: a great smooth horseshoe dome, a hinged spiny abdomen, and a long proud spike it rights itself with.",
          "science": "Limulus swims upside down beating its five pairs of book gills front to back; the telson steers and levers it right side up (Shuster et al. 2003).",
          "motion": MOTION}


def present(c):
    gone = set(ORDER[:max(0, 10 - c)])
    return lambda k: k not in gone


def layout(c):
    has = present(c)
    spine = [("dome", "horseshoe_crab_dome", "head", DOME)] + [m for m in SPINE if has(m[0])]
    out = CO.chain(spine, lap=0.0, name="spine")
    dome = out[0]
    for k, sx in ((1, 1.0), (2, -1.0)):
        if not has(f"horn{k}"):
            continue
        a = math.radians(HORN_RAKE)
        back = (sx * math.sin(a), 0.0, -math.cos(a))
        out.append({"id": f"horn{k}", "part": "horseshoe_crab_horn", "role": "body",
                    "p": [round(sx * HORN_AT[0] * DOME, 2), 0.0, round(dome["p"][2] + HORN_AT[1] * DOME, 2)],
                    "q": CO.quat_facing([-v for v in back], (1.0, 0.0, 0.0)), "s": HORN, "chain": f"horn{k}", "u": 0.0})
    abd = next((st for st in out if st["id"] == "abd1"), None)
    for k, sy in ((1, 1.0), (2, -1.0)):
        if abd is None or not has(f"gill{k}"):
            continue
        out.append({"id": f"gill{k}", "part": "horseshoe_crab_gill", "role": "gill",
                    "p": [0.0, round(sy * GILL_LIFT * abd["s"], 2), round(abd["p"][2], 2)],
                    "q": CO.quat_facing((0.0, 0.0, 1.0), (sy, 0.0, 0.0)), "s": GILL, "chain": f"gill{k}", "u": 0.0})
    return out


def motion(c, sts):
    """The gill books' metachronal heave, the abdomen's hinge pitch and the telson's steering wave (see MOTION)."""
    out = {}
    tel = [st for st in sts if st["chain"] == "spine" and st["role"] == "tail"]
    if tel:
        z0 = tel[0]["p"][2] + CO.load_part(tel[0]["part"])["front"] * tel[0]["s"]
        L = max(1.0, z0 - CO.tail_point(tel[-1])[2])
    for st in sts:
        part = CO.load_part(st["part"])
        if st["role"] == "gill":
            span = 11.0 * st["s"]
            sy = 1.0 if st["p"][1] > 0 else -1.0
            i = int(st["id"][-1]) - 1
            out[st["id"]] = {"a": (0.0, sy * MOTION["gill_heave"] * span, 0.0), "lag": i * MOTION["gill_lag"], "tilt": 0.0}
        elif st["part"] == "horseshoe_crab_abdomen":
            j = 0 if st["id"] == "abd1" else 1
            out[st["id"]] = {"a": (0.0, 0.0, 0.0), "lag": 0.1 * j, "tilt": math.radians(MOTION["hinge_pitch_deg"]), "hinge": (1.0, 0.0, 0.0)}
        elif st["role"] == "tail":
            u = min(1.0, (z0 - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L)
            amp = MOTION["telson_swing"] * L * u ** 1.5
            slope = MOTION["telson_swing"] * L * 1.5 * u ** 0.5 * 2 * math.pi / (MOTION["telson_wavelength"] * L)
            out[st["id"]] = {"a": (amp, 0.0, 0.0), "lag": u / MOTION["telson_wavelength"], "tilt": math.atan(slope), "hinge": (0.0, 1.0, 0.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Mass", "Gold")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "horseshoe_crab_dome"}, "Mass", "Gold"),      # the great smooth dome: armour, the gold shield
    ({"part": "horseshoe_crab_horn"}, "Mass", "Gold"),      # the horseshoe's two arms: the same shield
    ({"part": "horseshoe_crab_abdomen"}, "Mass", "Gold"),   # the hinged plates: armour, still in the shield's gold
    ({"part": "horseshoe_crab_gill"}, "Time", "Jade"),      # the book gills: the beat it swims by, a green band underneath
    ({"part": "horseshoe_crab_spike"}, "Charge", "Blue"),   # the telson: a spike, the blue lance
    ({"part": "horseshoe_crab_tip"}, "Charge", "Blue"),
]
