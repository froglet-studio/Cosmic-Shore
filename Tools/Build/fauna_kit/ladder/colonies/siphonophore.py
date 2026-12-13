"""Siphonophore (Giant: 20 to 30 crystals): a float, a column of swimming bells, and a long stem of feeding polyps,
each with a stinging line.

THE REAL ANIMAL (literal science): a physonect siphonophore such as Nanomia is a colony already: every bell and
every polyp is its own animal (a zooid) budded from one stem, each doing one job. A gas float leads; behind it the
swimming bells pulse; behind them the stem repeats a feeding unit (a mouth, one long tentacle of stinging side
branches, bracts) again and again. Zooids are smallest where they bud and largest furthest from it. A child draws:
a bead on a string, a bunch of little bells, then a long string with many hairs hanging off it.
THE HYPERSEA'S: nothing to invent: one zooid station is one member, one crystal. The only change is that there is
no up, so each station is turned from the last (bells a quarter, polyps a sixth) and the curtain goes all round.

WHAT WITHERS: the feeding stem from its tail, and now and then the last bell, so the share of bells holds (a bell
for about every three polyps); the float is the last. It is a siphonophore at 30, at 20 and at 11.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 3.4                 # a Giant's member scale: with it the colony is about a cell long at 30 crystals
BELL_SHARE = 0.28       # bells in the colony, of every member behind the float

# How it moves (science). The bells are the only motor. Costello, Colin, Gemmell, Dabiri and Sutherland (2015, Nature
# Communications 6:8158, Nanomia bijuga) showed the division of labour along the column: the young small bells by
# the float have the longest lever arm and turn the colony; the old large bells at the column's base give most of
# the thrust. Mackie (1964, Proc. R. Soc. B 159:366) described the two gaits: bells firing one after another in
# routine swimming, all at once in escape. The stem is muscular and shortens with each burst, so the lines are
# drawn in and trail out again. Our numbers (chosen, not measured): a bell squeezes to 0.8 of its width in a
# quarter of its cycle, 1.2 cycles a second, each bell an eighth of a cycle after the one ahead; the feeding stem
# shortens to 0.92 with each pass of the wave and its lines trail a slow wave, 0.12 of their length at the tips.
MOTION = {"kind": "pulse", "frequency_hz": 1.2, "squeeze_share": 0.25,
          "bells": {"role": "bell", "width_open": 1.0, "width_squeezed": 0.8, "squeeze_share": 0.25, "lag_cycles_per_bell": 0.125,
                    "formula": "bell j (1 by the float) is scaled across by r(phase - 0.125 j): 1.0 -> 0.8 over the first quarter of the cycle, back over the rest"},
          "stem": {"role": "polyp", "shortens_to": 0.92, "formula": "the spacing of the polyp stations breathes 1.0 -> 0.92 -> 1.0 once a cycle, a wave running tailward"},
          "lines": {"amplitude_tip": 0.12, "wavelength": 1.0, "formula": "each line sways across by amplitude_tip * its length * t^1.2 at share t, one wave a line, at 0.3 Hz"},
          "source": "Costello et al. 2015, Multi-jet propulsion organized by clonal development in a colonial siphonophore, Nature Communications 6:8158; Mackie 1964, Proc. R. Soc. B 159:366"}

COLONY = {"name": "Siphonophore", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "whale",
          "premise": "A colony that is one animal: a float, a column of pulsing bells, and a long stem of mouths, each trailing a stinging line.",
          "science": "Each station is a zooid with one job; young bells by the float steer and old bells at the base thrust (Costello et al. 2015); bells fire in sequence (Mackie 1964).",
          "motion": MOTION}


def counts(c):
    """(bells, polyps) of a colony of c crystals: built up one member at a time, so each count is the last plus one."""
    bells = polyps = 0
    for n in range(2, c + 1):
        if bells < round(BELL_SHARE * (n - 1)) or (bells == 0 and n == 2):
            bells += 1
        else:
            polyps += 1
    return bells, polyps


def layout(c):
    bells, polyps = counts(c)
    out = CO.chain([("float", "siph_float", "head", S * 0.8)], name="float")
    at = CO.tail_point(out[0])
    for j in range(1, bells + 1):                       # a bell's scale by its place: small by the float, full at the column's base
        s = S * min(1.0, 0.62 + 0.07 * j)
        a = math.radians(90.0 * (j - 1))
        st = CO.chain([(f"b{j}", "siph_bell", "bell", round(s, 4))], start=at, side=(math.cos(a), math.sin(a), 0.0), name="bells", first_at_start=False)[0]
        st["u"] = round((j - 1) / max(1, bells - 1), 4)
        out.append(st)
        at = CO.tail_point(st)
    for j in range(1, polyps + 1):                      # and a polyp's: the stem's oldest, largest stations are at its tail
        s = S * min(1.1, 0.7 + 0.025 * j)
        a = math.radians(60.0 * (j - 1))
        st = CO.chain([(f"p{j}", "siph_polyp", "polyp", round(s, 4))], start=at, side=(math.cos(a), math.sin(a), 0.0), name="stem", first_at_start=False)[0]
        st["u"] = round((j - 1) / max(1, polyps - 1), 4)
        out.append(st)
        at = CO.tail_point(st)
    return out


def motion(c, sts):
    """Each station's share (colony.MOTION_FORMULA): the bells squeeze one after another from the float back; the
    feeding stem swings gently behind them, more toward its tail, a wave an eighth of a cycle a station."""
    out = {}
    polyps = [st for st in sts if st["role"] == "polyp"]
    length = math.dist(sts[0]["p"], sts[-1]["p"]) if len(sts) > 1 else 0.0
    for st in sts:
        if st["role"] == "bell":
            j = int(st["id"][1:])
            out[st["id"]] = {"sq": (MOTION["bells"]["width_open"], MOTION["bells"]["width_squeezed"]), "lag": MOTION["bells"]["lag_cycles_per_bell"] * j}
        elif st["role"] == "polyp":
            j = int(st["id"][1:])
            u = j / max(1, len(polyps))
            amp = 0.03 * length * u ** 1.5
            spacing = length / max(1, len(sts) - 1)
            out[st["id"]] = {"a": (amp, 0.0, 0.0), "lag": 0.125 * j, "tilt": math.atan(amp * 2 * math.pi / (8 * spacing)), "hinge": (0.0, 1.0, 0.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Charge", "Blue")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "siph_float"}, "Space", "Ruby"),       # the gas float: Space
    ({"part": "siph_bell"}, "Time", "Blue"),         # the swimming bells pulse: Time
    ({"id": "p(3|6|9|12|15|18|21)"}, "Charge", "Ruby"),   # every third polyp is a red-banded stinger, the rest blue
    ({"part": "siph_polyp"}, "Charge", "Blue"),      # the stinging polyps: Charge
]
