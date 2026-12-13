"""Sailfish (Big: 3 to 10 crystals): a rapier bill, a trunk of segments that raise THE SAIL, the tail stock and the
deep crescent tail.

THE REAL ANIMAL: Istiophorus platypterus: a long, narrow, laterally flattened billfish. Its first dorsal fin is a sail
of long spines and membrane running most of its back, taller than the body is deep (about 1.5 times); the upper jaw is
a round bill about a fifth of its length; the caudal fin is a deep lunate crescent on a narrow keeled stock. It folds
the sail into a groove to sprint and raises it, with the pelvic and anal fins, to look bigger and corral a bait ball,
then slashes the bill sideways through the school (Domenici et al. 2014, Proc. R. Soc. B 281:20140444; Marras et al.
2015, Integr. Comp. Biol. 55:719). A child draws: a long fish with a huge fan on its back, a sword nose, a V tail.
THE HYPERSEA'S: with no up, the sail is raised on both faces (N = 2): a towering double fan. EXAGGERATED (bonkers, on
purpose): the sail's spines reach about five times the trunk's half-depth from the axis (a real one, about 1.5 times
the whole depth), the bill is longer than the skull twice over and carries the colony's sting at its point (the
slash), and the crescent's lobes span almost as tall as the sail. Everything else is a narrow, clean, tapering trunk.

WHAT WITHERS: the bare rear trunk, then the sail's segments, from the rear forward; then the tail stock; then the crescent; the first
(tallest) sail segment is the last thing the bill loses. So a sailfish is a sailfish at 10 crystals and at 3 (bill,
sail, crescent), at 2 it is a bill under a sail, and at 1 the bill alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

BILL = 2.5                                        # the head and bill's scale
SAILS = [2.55, 2.47, 2.22, 2.0, 1.8]             # each sail segment's scale by its place: the mast (first) is the tallest; then each 0.9 of the last (its spines fall 0.9 too, so the crest is one line)
TRUNK = [1.66, 1.54]                              # the two bare rear segments behind the sail
PED = 0.95                                        # the tail stock's scale over the segment ahead of it
TAIL = 2.4                                        # the crescent's scale (fixed: it is the same tail at every count)
NAPE = 6.6                                        # how far behind the head's crystal (in head units) the first segment's crystal sits: its front nests in the nape

# How it swims (science, with the numbers marked). Billfish swim thunniform: the body is stiff and nearly all the
# side-to-side bending is in the peduncle and the lunate tail (Lindsey 1978, Form, function and locomotory habits in
# fish, Fish Physiology vol. 7). Efficient swimmers cruise at a Strouhal number St = f A / U of 0.2 to 0.4 (Triantafyllou
# et al. 1993, J. Fluids Struct. 7:205); we take St = 0.3 and a peak-to-peak tail amplitude A = 0.2 L (chosen, the usual
# figure for scombrids, from memory, not looked up for sailfish). A cruise of U = 1 L/s (chosen) gives f = St U / A =
# 1.5 Hz. Thunniform: the amplitude grows with the CUBE of the share along the body (chosen, stiffer than the whale's
# square), 0.1 L at the tail; the wave is about 1.25 L long (chosen: under one wave on the body). The beat is lateral:
# in the colony's x, so the sail (in y) stays upright and the bill sweeps side to side as the head recoils: the slash.
MOTION = {"kind": "wave", "squeeze_share": 0.33, "plane": "lateral (the colony's x)", "strouhal": 0.3, "amplitude_tail": 0.1, "amplitude_pow": 3.0,
          "frequency_hz": 1.5, "cruise_lengths_per_s": 1.0, "wavelength": 1.25, "head_recoil": 0.012,
          "formula": "x(u, t) = amplitude_tail * L * u^3 * sin(2 pi (frequency_hz * t - u / wavelength)), u = a station's share along the body; the head recoils by head_recoil * L",
          "source": "Thunniform mode: Lindsey 1978 (Fish Physiology vol. 7); Strouhal 0.2 to 0.4: Triantafyllou, Triantafyllou and Grosenbaugh 1993; "
                    "sail and bill use: Domenici et al. 2014, Proc. R. Soc. B 281:20140444. Amplitude, cruise and wavelength chosen."}

COLONY = {"name": "Sailfish", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "tadpole",
          "premise": "A sailfish of many crystals: a rapier bill with the sting at its point, a towering double sail, and the deep crescent that drives it.",
          "science": "Thunniform: a stiff body and a lunate tail beating side to side at Strouhal 0.3 (Lindsey 1978; Triantafyllou et al. 1993); the sail raised to herd, the bill slashed (Domenici et al. 2014).",
          "motion": MOTION}


def members(c):
    """The trunk's members for c crystals, head (bill) excluded: (id, part, role, scale), front first."""
    out = []
    if c >= 2:
        out.append(("sail1", "sailfish_mast", "body", SAILS[0]))
    for i in range(1, max(1, c - 3)):
        if i < len(SAILS):
            out.append((f"sail{i + 1}", "sailfish_sail", "body", SAILS[i]))
        else:
            out.append((f"trunk{i + 1}", "sailfish_trunk", "body", TRUNK[i - len(SAILS)]))
    if c >= 4:
        out.append(("ped", "sailfish_ped", "body", round(out[-1][3] * PED, 3)))
    if c >= 3:
        out.append(("tail", "sailfish_tail", "tail", TAIL))
    return out


def layout(c):
    # the head is set FACING THE TAIL: its crystal at the nape, its skull and bill grown "behind" it, the way the colony swims
    head = {"id": "bill", "part": "sailfish_bill", "role": "head", "p": [0.0, 0.0, 0.0], "q": CO.quat_facing((0.0, 0.0, -1.0)),
            "s": BILL, "chain": "spine", "u": 0.0}
    out = [head]
    items = members(c)
    if items:
        out += CO.chain(items, start=(0.0, 0.0, -NAPE * BILL), lap=0.0, name="spine")
    for i, st in enumerate(out):
        st["u"] = round(i / max(1, len(out) - 1), 4)
    return out


def motion(c, sts):
    """Each station's share of the beat (colony.MOTION_FORMULA): heave in x growing with the cube of its share along the
    body, the wave running tailward, and the yaw that keeps each member along the wave."""
    head = CO.load_part("sailfish_bill")
    front = sts[0]["p"][2] + head["back"] * sts[0]["s"]                 # the sting's point (the head faces the tail)
    L = max(1.0, front - (CO.tail_point(sts[-1])[2] if len(sts) > 1 else sts[0]["p"][2] - head["front"] * sts[0]["s"]))
    out = {}
    for st in sts:
        part = CO.load_part(st["part"])
        mid = st["p"][2] if st["id"] == "bill" else st["p"][2] - 0.5 * part["rear"] * st["s"]
        u = min(1.0, (front - mid) / L)
        amp = MOTION["amplitude_tail"] * L * u ** MOTION["amplitude_pow"]
        if st["id"] == "bill":
            amp = MOTION["head_recoil"] * L                                # the head's recoil swings the bill: the slash
        slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)                # the wave's steepest slope there (the growth of the amplitude along the body is a quarter cycle out, so it is left out)
        out[st["id"]] = {"a": (amp, 0.0, 0.0), "lag": u / MOTION["wavelength"], "tilt": TILT_SIGN * math.atan(slope), "hinge": (0.0, 1.0, 0.0)}
    return out


TILT_SIGN = 1.0      # yaw about the colony's y in the sense that keeps a member along the wave (measured: joints open by 7 u at worst; the other sense, 31 u)


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Time", "Blue")
RECIPE = [
    ({"id": "bill"}, "Charge", "Blue"),                   # the rapier and its sting: the slash
    ({"id": "sail[1-3]"}, "Space", "Gold"),               # (sail1 is the mast: the sail's tall leading fan)               # the tall front of the sail: a membrane raised, painted gold
    ({"part": "sailfish_sail"}, "Time", "Blue"),          # the rear of the sail: the sprinting body, the sail folding
    ({"part": "sailfish_trunk"}, "Time", "Blue"),
    ({"part": "sailfish_ped"}, "Time", "Blue"),           # the stock and the crescent: the beat
    ({"part": "sailfish_tail"}, "Time", "Gold"),          # the crescent, its tips in the sail's gold
]
