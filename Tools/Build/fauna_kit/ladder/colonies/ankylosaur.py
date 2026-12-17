"""Ankylosaur (Giant: 20 to 30 crystals): a low, wide dome of armour bands with a fringe of side spikes, a short
horned wedge in front, a tapering tail and a HUGE bony club at its end.

THE REAL ANIMAL: an ankylosaurid (Ankylosaurus, Euoplocephalus): a broad, low body roofed by a continuous shield of
osteoderms in transverse bands, keeled lateral osteoderms projecting along the flanks, a skull broader than long with
squamosal horns at its rear corners, and a tail whose rear half is a stiff "handle" of vertebrae locked by ossified
tendons, carrying a club of large osteoderms that it swung sideways (Arbour 2009, PLoS ONE 4(8): e6738; Arbour and
Currie 2016, J. Syst. Palaeontol. 14:385; Scheyer and Sander 2004 on osteoderm histology). A child draws: a wide
armoured dome with bumps, spikes along its sides, and a tail with a big ball on the end.
THE HYPERSEA'S: no up, so the dome is a lens (both broad faces armoured); seven bands swell to a dome in the middle;
each band wears one spike each side, longest at the shoulder; the wedge in front has two swept horns. EXAGGERATED
(chosen): the spikes reach out further than the dome is wide (from above the dome wears a fringe of horns), and the
club is two thirds of the dome's width and as long as two bands: from any side the club is the second biggest thing.

WHAT WITHERS (ORDER, first to go first): the fringe and the tail from their ends inward: rear and front spike pairs,
the tail's tip segments, the end bands; at 11 crystals (hurt_to + 1) it is snout, four bands, two spike pairs, one
tail segment and the club: still a spiked dome with a club. Then the last bands, the tail stock, the spikes; at 3 it
is snout, one band and the club; at 2 the band and club; the band (the core of the shield) is last.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

BANDS = [2.5, 3.3, 3.9, 4.15, 4.0, 3.6, 3.0]          # each dome band's scale by its place: a dome swelling in the middle (chosen)
SPIKES = [2.6, 2.9, 2.6, 2.4, 2.3, 2.2, 2.4]          # each band's flank spike scale by its place: longest at the shoulder (chosen)
TAILS = [3.0, 2.7, 2.5, 2.3, 2.2, 2.1, 2.0]           # tail segments, tapering to the handle (chosen)
SNOUT = 3.6
NECK = 6.0                                            # the wedge sits this far (its own units) further ahead than flush: a short neck (chosen)
CLUB = 3.8                                            # the club (chosen, exaggerated): 190 u across against a 216 u dome band (430 u with its spikes)
SWEEP = [-5.0, 22.0, 36.0, 38.0, 40.0, 44.0, 50.0]   # degrees each row's spikes sweep back from straight out, by place: a fan (chosen)
RIM_IN = 0.86                                         # a spike's crystal sits this share of the band's half-width out, inside its skin
RIM_Z = 8.0                                           # and this far (member units) behind the band's crystal
A_DOME = 26.0                                         # parts/ankylosaur_dome.py: the band's half-width at scale 1

ORDER = ["f7a", "f7b", "f1a", "f1b", "t7", "f6a", "f6b", "t6", "s7", "f2a", "f2b", "t5", "s6", "t4", "f5a", "f5b", "s1",
         "t3", "t2",                       # -> 11: snout, s2..s5, f3, f4, t1, club
         "s5", "t1", "f4a", "f4b", "s4", "f3a", "f3b", "snout", "s2", "club"]       # -> 1: s3, the core of the shield
assert len(ORDER) == 29 and len(set(ORDER)) == 29

# How it moves. The real animal walked; as a HyperSea swimmer it keeps the one motion its anatomy is known for: the
# tail swung side to side, the club as the hammer. Arbour (2009, PLoS ONE 4:e6738) estimated the tail could swing
# the club laterally through a wide arc (roughly 100 degrees, from memory, not looked up) with the handle held stiff
# by ossified tendons, so the bending is all near the tail's root. Chosen: 0.35 Hz (a slow heavy swing); each tail
# segment turns about the travel plane's normal by a share growing linearly from 0.02 rad at the dome to 0.3 rad at the
# club, and the segments' sways and lags are SOLVED joint by joint so the chain never parts (worst joint gap while
# moving 0.5 u at 30 crystals, 0 at rest). The dome bands breathe a little (0.97 across); snout and spikes ride still.
# What the one formula cannot do: the club cannot hold a pose and then snap (one sine wave a station), so the strike is
# drawn as a steady swing.
MOTION = {"kind": "swing", "frequency_hz": 0.35, "squeeze_share": 0.5, "plane": "lateral (x)", "tilt_root": 0.02, "tilt_club": 0.3, "tilt_pow": 1.0,
          "dome_sq": [1.0, 0.97],
          "formula": "tail station i turns about y by tilt_i cos(2 pi x_i), tilt_i growing linearly from tilt_root at the dome to tilt_club at the club; its sway a_i sin(2 pi x_i) along x and its lag solved joint by joint so its front rides the tail point of the station before it",
          "source": "Arbour 2009, Estimating impact forces of tail club strikes by ankylosaurid dinosaurs, PLoS ONE 4(8): e6738 (the stiff handle and the lateral swing); numbers chosen"}

COLONY = {"name": "Ankylosaur", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "whale",
          "premise": "An armoured dome of bony bands with a fringe of side spikes, a horned wedge in front, and a huge bony club swung on a stiff tail.",
          "science": "Ankylosaurid: a shield of osteoderms in transverse bands, lateral spikes, squamosal horns, a tail club of large osteoderms swung laterally by a handle stiffened with ossified tendons (Arbour 2009; Arbour and Currie 2016).",
          "motion": MOTION}

FWD = (0.0, 0.0, 1.0)


def _span(a, sa, b, sb):
    """How far member b's crystal sits behind member a's when b follows a in a chain."""
    two = CO.chain([("a", a, "x", sa), ("b", b, "x", sb)])
    return two[0]["p"][2] - two[1]["p"][2]


# the bands' crystals by place (fixed: survivors never move when a band withers)
BAND_Z = [0.0]
for i in range(1, 7):
    BAND_Z.append(BAND_Z[-1] - _span("ankylosaur_dome", BANDS[i - 1], "ankylosaur_dome", BANDS[i]))


def layout(c):
    gone = set(ORDER[:30 - c])
    have = lambda k: k not in gone
    out = []
    bands = [i for i in range(7) if have(f"s{i + 1}")]
    for i in bands:
        out.append({"id": f"s{i + 1}", "part": "ankylosaur_dome", "role": "body", "p": [0.0, 0.0, round(BAND_Z[i], 2)],
                    "q": CO.quat_facing(FWD), "s": BANDS[i], "chain": "dome", "u": round(i / 6, 4)})
    first, last = bands[0], bands[-1]
    if have("snout"):
        z = BAND_Z[first] + _span("ankylosaur_snout", SNOUT, "ankylosaur_dome", BANDS[first]) + NECK * SNOUT
        out.append({"id": "snout", "part": "ankylosaur_snout", "role": "head", "p": [0.0, 0.0, round(z, 2)], "q": CO.quat_facing(FWD),
                    "s": SNOUT, "chain": "dome", "u": 0.0})
    # the flank spikes: one each side of its band, out and swept back
    for i in bands:
        s = BANDS[i]
        for side, sx in (("a", 1.0), ("b", -1.0)):
            k = f"f{i + 1}{side}"
            if not have(k):
                continue
            t = math.radians(SWEEP[i])
            out_dir = (sx * math.cos(t), 0.0, -math.sin(t))
            p = [sx * A_DOME * RIM_IN * s, 0.0, BAND_Z[i] - RIM_Z * s]
            out.append({"id": k, "part": "ankylosaur_spike", "role": "limb", "p": [round(v, 2) for v in p],
                        "q": CO.quat_facing([-v for v in out_dir], (0.0, 1.0, 0.0)), "s": SPIKES[i], "chain": f"fringe{i + 1}", "u": 1.0})
    # the tail and its club, chained from the rearmost band
    items = [("anchor", "ankylosaur_dome", "body", BANDS[last])]
    items += [(f"t{j + 1}", "ankylosaur_tail", "body", TAILS[j]) for j in range(7) if have(f"t{j + 1}")]
    if have("club"):
        items.append(("club", "ankylosaur_club", "tail", CLUB))
    if len(items) > 1:
        ch = CO.chain(items, start=(0.0, 0.0, BAND_Z[last]), name="tail")
        out += [st for st in ch if st["id"] != "anchor"]
    return out


SIGN = 1.0       # the motion formula's tilt sense about +y, measured: with +1 the joints hold to 0.5 u while moving (with -1, 11 u)


def motion(c, sts):
    """The tail's lateral swing, solved JOINT BY JOINT (see MOTION): each tail station turns about y by
    tilts[i] cos(2 pi x_i), and its crystal's sway a_i sin(2 pi x_i) is chosen so that its front rides the tail point of
    the station before it: (a_i + i s F_i t_i) e^(-i psi_i) = H_(i-1) - i s L_(i-1) t_(i-1) e^(-i psi_(i-1)), one complex
    equation that gives a_i and lag_i = psi_i / 2 pi. The root segment barely turns, so its front stays on the dome;
    the turn grows toward the club. The bands breathe a little; the snout and spikes ride still."""
    out = {}
    for st in sts:
        if st["part"] == "ankylosaur_dome":
            out[st["id"]] = {"sq": tuple(MOTION["dome_sq"]), "lag": 0.0}
    tail = sorted([st for st in sts if st["chain"] == "tail"], key=lambda st: -st["p"][2])
    n = len(tail)
    prev = None
    for i, st in enumerate(tail):
        part = CO.load_part(st["part"])
        F = (part["front"] - part["nest"]) * st["s"]
        L = part["rear"] * st["s"]
        tau = MOTION["tilt_root"] + (MOTION["tilt_club"] - MOTION["tilt_root"]) * (i / max(1, n - 1)) ** MOTION["tilt_pow"]
        if prev is None:
            H, psi, a = 0j, 0.0, 0.0
        else:
            H0, t0, psi0, L0 = prev
            R = H0 - 1j * SIGN * L0 * t0 * cmath.exp(-1j * psi0)
            a = math.sqrt(max(0.0, abs(R) ** 2 - (F * tau) ** 2))
            psi = cmath.phase(a + 1j * SIGN * F * tau) - cmath.phase(R) if abs(R) > 1e-9 else 0.0
            H = a * cmath.exp(-1j * psi)
        prev = (H, tau, psi, L)
        out[st["id"]] = {"a": (a, 0.0, 0.0), "lag": (psi / (2 * math.pi)) % 1.0, "tilt": tau, "hinge": (0.0, 1.0, 0.0)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Mass", "Jade")
RECIPE = [
    ({"part": "ankylosaur_club"}, "Charge", "Gold"),          # the club: the strike, in the warning colour
    ({"id": "f[1357][ab]"}, "Charge", "Gold"),                 # every other row of spikes: gold stings banded with jade armour
    ({"part": "ankylosaur_spike"}, "Mass", "Jade"),            # the rest of the fringe: armour
    ({"part": "ankylosaur_dome"}, "Mass", "Jade"),             # the shield: Mass, the lead colour
    ({"part": "ankylosaur_snout"}, "Mass", "Gold"),            # the horned wedge: a gold crown
    ({"id": "t[567]"}, "Mass", "Jade"),                        # the stiff handle: locked by ossified tendons, armour
    ({"part": "ankylosaur_tail"}, "Time", "Ruby"),             # the tail's root: the swing's engine, a ruby band
]
