"""Oarfish (Giant: 20 to 30 crystals): a head with a blazing crest, two oars, a long straight ribbon of segments
edged with one continuous fin, and a tail that narrows to a sting.

THE REAL ANIMAL: the giant oarfish, Regalecus glesne, the longest bony fish (to about 8 m, reports of more): a
ribbon of a body, deep but thin, silver with dark streaks; one red dorsal fin of about 400 rays from the head to the
tail's tip, its first rays lengthened into a crest of red streamers; two pelvic fins that are each one long ray with
a paddle at its tip. It swims by sending waves down the dorsal fin while the body stays straight, and it often hangs
head up (Benfield et al. 2013, J. Fish Biol. 83:28). It sheds the end of its tail and heals over (Roberts 2012,
Zoosystema 34:1). A child draws: a very long flat ribbon, a red mohawk of a crest, a red frill along the whole edge.
THE HYPERSEA'S: exaggerated in three places, and kept plain elsewhere: the crest is a plume three body depths tall
(real: about one), the oars twice the body's depth and swept back, and the continuous fin as tall again as the blade
it edges (real: lower); the ribbon is about 28 depths long, fin to fin. With no
up, the fin and the crest stand on both edges of the blade (N = 2). The body is NOT a dragon's S: every member
lies on one straight line, and only the fin moves.

WHAT WITHERS: the tail end, as the real fish sheds it: segments go from the rear forward and the tail point closes up
behind what is left; then the oars; the crest-head is the last. So it is an oarfish at 30, at 20, at 11 (head, oars,
eight segments and the point), and at 3 (head, oars, point).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 3.4                       # a Giant's member scale (the siphonophore's): the oarfish is about a cell long at 30
SEGS = 27                     # ribbon segments at the top count


def seg_scale(i):
    """Segment i's scale (1 behind the oars), by its PLACE: full depth for the fore third, then a long slow taper."""
    u = (i - 1) / (SEGS - 1)
    return round(S * (1.0 if u < 0.3 else 1.0 - 0.42 * ((u - 0.3) / 0.7) ** 1.3), 4)


# How it swims (science). Amiiform: undulations of the long dorsal fin drive it, the body held straight and often
# vertical. Benfield et al. (2013, Five in situ observations of live oarfish Regalecus glesne, J. Fish Biol. 83:28)
# filmed it from ROVs holding still or moving slowly by fin waves with the body rigid. Our numbers (chosen, not
# measured): 1.0 wave a second down the fin, a wavelength of four segments, the fin's height (and the blade with it:
# the formula scales a member across, not its fin alone) dipping to 0.82 as the crest of the wave passes. The body
# does not heave: a = 0. The crest rays and the oars sway in their own parts (spindle sway), not in this formula.
MOTION = {"kind": "fin wave (amiiform)", "frequency_hz": 1.0, "squeeze_share": 0.5, "wavelength_segments": 4.0,
          "fin": {"width_open": 1.0, "width_squeezed": 0.82, "lag_cycles_per_segment": 0.25,
                  "formula": "member j behind the head is scaled across by 1.0 -> 0.82 -> 1.0 at phase t - 0.25 j: a wave of fin height running tailward"},
          "body": "straight: no heave, no pitch",
          "source": "Benfield et al. 2013, Five in situ observations of live oarfish Regalecus glesne, J. Fish Biol. 83:28 (amiiform, body rigid); numbers chosen"}

COLONY = {"name": "Oarfish", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "whale",
          "premise": "A ribbon a cell long: a blazing crest, two oars, one red fin from end to end, a sting at the point.",
          "science": "Amiiform swimming: waves down the long dorsal fin, the body held straight (Benfield et al. 2013); it sheds its tail end (Roberts 2012).",
          "motion": MOTION}


def members(c):
    out = [("head", "oarfish_head", "head", S)]
    if c >= 3:
        out.append(("oar", "oarfish_oar", "body", S))
    for i in range(1, max(0, c - 3) + 1):
        out.append((f"s{i}", "oarfish_seg", "body", seg_scale(i)))
    if c >= 2:
        out.append(("tail", "oarfish_tail", "tail", out[-1][3]))
    return out


def layout(c):
    return CO.chain(members(c), name="ribbon")


def motion(c, sts):
    out = {}
    for j, st in enumerate(sts):
        if j == 0:
            continue
        out[st["id"]] = {"sq": (MOTION["fin"]["width_open"], MOTION["fin"]["width_squeezed"]), "lag": MOTION["fin"]["lag_cycles_per_segment"] * j}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Time", "Ruby")
RECIPE = [
    ({"part": "oarfish_head"}, "Space", "Ruby"),            # the crest: a plume of long thin streamers, all reach: Space, blazing red
    ({"part": "oarfish_oar"}, "Space", "Ruby"),             # the oars: two long reaching rays
    ({"part": "oarfish_tail"}, "Charge", "Blue"),           # the silver point and its sting
    ({"id": r"s(3|6|9|12|15|18|21|24|27)"}, "Charge", "Blue"),   # every third length a silver band whose fin rays are spines
    ({"part": "oarfish_seg"}, "Time", "Ruby"),              # the ribbon's red fin drives it: Time
]
