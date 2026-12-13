"""Whale (Big: 3 to 10 crystals): a brow of baleen, shoulders with two long flippers, a barrel of ribs, a tail stock
and the flukes.

THE REAL ANIMAL: a baleen whale: a head a quarter to a third of the body, flippers at the shoulder, the trunk widest
just behind them and tapering to the peduncle, flukes a quarter of the length across. A child draws: a long fat
teardrop with a smiling head and a V tail.
THE HYPERSEA'S: Garrett: "groups of tadpoles could swarm as a whale and then transform into a whale. a whale could
have many crystals". Each member is one tadpole's crystal grown into one part of the whale.

WHAT WITHERS: the trunk goes first, from its rear rib forward; then the flippers; then the tail stock; the flukes
are the last thing a brow loses. So a whale is a whale at 10 crystals and at 3 (brow, tail stock, flukes: the
teardrop with a V tail), and what is left at 1 is a brow alone: the big tadpole it grew from.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

RIBS = [2.85, 2.8, 2.6, 2.3, 1.95, 1.65]        # each rib's own scale, by its place: the trunk swells behind the shoulders, then tapers
SCALE = {"brow": 2.6, "fin": 2.75}
PED = 1.2                                        # the tail stock's scale over the member ahead of it: its mouth (12.6) sits inside that wall (17.2)
FLUKE = (1.9, 0.11)                              # the flukes' scale: 1.9 and 0.11 a crystal, so they span a quarter to a third of the whale at every count

# How it swims (science). A cetacean's stroke is dorso-ventral: the peduncle and flukes heave up and down, and nearly
# all the bending is in the rear third. Rohr and Fish (2004, J. Exp. Biol. 207:1633) measured cetaceans cruising at a
# Strouhal number St = f A / U of 0.2 to 0.3 with a peak-to-peak fluke amplitude A about 0.2 of the body length L.
# With St = 0.3, A = 0.2 L and a cruise of U = 0.5 L per second, f = St U / A = 0.75 Hz. The wave runs head to tail
# with a length of about 1.1 L (under one wave on the body), and its amplitude grows with the square of the share
# along the body: 0 at the brow, 0.1 L (half of A) at the flukes.
MOTION = {"kind": "wave", "squeeze_share": 0.33, "plane": "dorso-ventral (the member's own y)", "strouhal": 0.3, "amplitude_tail": 0.1, "amplitude_pow": 2.0,
          "frequency_hz": 0.75, "cruise_lengths_per_s": 0.5, "wavelength": 1.1,
          "formula": "y(u, t) = amplitude_tail * L * u^2 * sin(2 pi (u / wavelength - frequency_hz * t)), u = a station's share along the spine",
          "source": "Rohr and Fish 2004, Strouhal numbers and optimization of swimming by odontocete cetaceans, J. Exp. Biol. 207:1633"}

COLONY = {"name": "Whale", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "tadpole",
          "premise": "A whale of many crystals: a baleen brow, two long flippers, a barrel of ribs and the flukes that drive it.",
          "science": "Dorso-ventral oscillation of the peduncle and flukes at Strouhal 0.3, amplitude 0.2 L peak to peak at the flukes (Rohr and Fish 2004).",
          "motion": MOTION}


def members(c):
    """Which members a whale of c crystals has, head first: (id, part, role, scale)."""
    out = [("brow", "whale_brow", "head", SCALE["brow"])]
    if c >= 4:
        out.append(("fin", "whale_fin", "body", SCALE["fin"]))
    for i in range(max(0, c - 4)):
        out.append((f"rib{i + 1}", "whale_rib", "body", RIBS[i]))
    if c >= 3:
        out.append(("ped", "whale_ped", "body", round(out[-1][3] * PED, 3)))      # the stock takes up the girth of whatever it follows
    if c >= 2:
        out.append(("fluke", "whale_fluke", "tail", round(FLUKE[0] + FLUKE[1] * c, 3)))
    return out


FIN_ROLL = 40.0      # degrees the shoulders are rolled out of the flukes' plane: from any side one flipper shows below the body and one above it


def layout(c):
    out = CO.chain(members(c), lap=0.0, name="spine")
    a = math.radians(FIN_ROLL)
    for st in out:
        if st["id"] == "fin":
            st["q"] = CO.quat_facing((0.0, 0.0, 1.0), (math.cos(a), math.sin(a), 0.0))
    return out


def motion(c, sts):
    """Each station's share of the stroke (colony.MOTION_FORMULA): heave in the member's own y, growing with the square
    of its share along the body, the wave running tailward; and the pitch that keeps each member along the wave."""
    front = sts[0]["p"][2] + CO.load_part(sts[0]["part"])["front"] * sts[0]["s"]
    L = max(1.0, front - CO.tail_point(sts[-1])[2])
    out = {}
    for st in sts:
        part = CO.load_part(st["part"])
        u = min(1.0, (front - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L)      # the member's middle, as a share of the body
        amp = MOTION["amplitude_tail"] * L * u ** MOTION["amplitude_pow"]
        slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)                      # the wave's steepest slope there
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": u / MOTION["wavelength"], "tilt": -math.atan(slope), "hinge": (1.0, 0.0, 0.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Mass", "Blue")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "whale_brow"}, "Mass", "Jade"),        # the great baleen brow: the gentle giant's head, in the second colour
    ({"part": "whale_fin"}, "Space", "Blue"),        # the long flippers: the one wide, thin, reaching thing it owns
    ({"part": "whale_rib"}, "Mass", "Blue"),         # the barrel: bulk is Mass
    ({"part": "whale_ped"}, "Time", "Blue"),         # the tail stock and the flukes are the stroke: Time, the quick one
    ({"part": "whale_fluke"}, "Time", "Jade"),
]
