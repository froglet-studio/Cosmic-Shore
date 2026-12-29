"""Giant Axolotl (Giant: 20 to 30 crystals): a broad smiling head crowned with six great feathered gill plumes, a soft
ringed body on four short splayed limbs, and a long tail with a broad leaf of fin from the hips to the point.

THE REAL ANIMAL (Ambystoma mexicanum): a child draws a wide smiling head with three feathery plumes each side, four
little legs with fingers, a long finned tail. The axolotl regrows lost limbs, tail, spinal cord and even parts of its
heart and brain (a textbook regeneration model), and keeps its larval gills all its life.
THE HYPERSEA'S: plumes, limbs and fin share ONE plane (the icon plane), the lesson of the small Axolotl's ROUND 7, so
one view shows the whole animal; the plumes are exaggerated (Garrett 2026-12-13). Regrowth is this colony's whole
nature: it is the Time form of the Giants, a body that loses crystals and grows them back member by member.

WHAT WITHERS: first the ten small leaves nearest the point; then body rings and tail leaves alternately, so the
proportions hold (a short tail on a long body would read as a newt or a lizard); then the hind limbs, the fore limbs,
and last the tail's point with the stings. At 10 crystals it is head, shoulders, three body rings, hips, three tail
leaves and the point: still the whole axolotl. At 1 it is the head alone, the gill crown.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

TRUNK = [2.7, 2.78, 2.82, 2.84, 2.84, 2.82, 2.78, 2.74, 2.68, 2.62]        # each body ring's scale by its place: a soft even tube
TAIL = [round(2.5 - 1.3 * i / 15, 3) for i in range(16)]                # each tail leaf's scale by its place: tapering to the point
SCALE = {"crown": 4.3, "fore": 2.6, "hind": 2.5, "tip": 1.3}

# How it swims (science, from memory, not looked up): a salamander in water folds its limbs back and swims by a lateral
# travelling wave down the body and tail, the amplitude growing toward the tail tip (Frolich and Biewener 1992, J.
# Exp. Biol. 162:107, on the tiger salamander, an axolotl's close relative: from memory). Its wave is long-bodied and
# eel-like (under one wavelength on the body). Numbers chosen: tail amplitude 0.12 L, growth u^1.6, wavelength 0.85 L,
# 0.6 Hz for a body this size. The beat lies across the icon plane (the member's own y).
MOTION = {"kind": "wave", "squeeze_share": 0.3, "plane": "across the icon plane (the member's own y)", "amplitude_tail": 0.12, "amplitude_pow": 1.6,
          "frequency_hz": 0.6, "wavelength": 0.85,
          "formula": "y(u, t) = amplitude_tail * L * u^1.6 * sin(2 pi (u / wavelength - frequency_hz * t)), u = share along the spine",
          "source": "Frolich and Biewener 1992, J. Exp. Biol. 162:107 (salamander aquatic undulation; from memory); numbers chosen"}

COLONY = {"name": "Giant Axolotl", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "great_hammerhead",
          "premise": "A giant axolotl: a broad smiling head crowned with six great feathered gills, four little splayed limbs, and a long leaf-finned tail.",
          "science": "Salamander aquatic undulation, amplitude growing to the tail tip (Frolich and Biewener 1992); lifelong regrowth of limbs and tail (neoteny, regeneration).",
          "motion": MOTION}

# the c-th id joins at c crystals; the reverse is the wither order
ORDER = ["crown", "tip", "fore", "hind", "trunk1", "tail1", "trunk2", "tail2", "trunk3", "tail3"]
for _i in range(4, 11):              # the rest: body rings alternating with the larger tail leaves, then the small leaves toward the
    ORDER += [f"trunk{_i}", f"tail{_i}"] if _i < 7 else [f"trunk{_i}"]      # point (a ring joining moves the leaves behind it by its
ORDER += [f"tail{_i}" for _i in range(7, 17)]                               # length: done while they are big enough that it is one station)


def members(c):
    have = set(ORDER[:c])
    out = [("crown", "giant_axolotl_crown", "head", SCALE["crown"])]
    if "fore" in have:
        out.append(("fore", "giant_axolotl_fore", "body", SCALE["fore"]))
    for i in range(10):
        if f"trunk{i + 1}" in have:
            out.append((f"trunk{i + 1}", "giant_axolotl_trunk", "body", TRUNK[i]))
    if "hind" in have:
        out.append(("hind", "giant_axolotl_hind", "body", SCALE["hind"]))
    for i in range(16):
        if f"tail{i + 1}" in have:
            out.append((f"tail{i + 1}", "giant_axolotl_tail", "tail", TAIL[i]))
    if "tip" in have:
        out.append(("tip", "giant_axolotl_tip", "tail", SCALE["tip"]))
    return out


def layout(c):
    return CO.chain(members(c), lap=0.0, name="spine")


def motion(c, sts):
    front = sts[0]["p"][2] + CO.load_part(sts[0]["part"])["front"] * sts[0]["s"]
    L = max(1.0, front - CO.tail_point(sts[-1])[2])
    out = {}
    for st in sts:
        part = CO.load_part(st["part"])
        u = min(1.0, (front - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L)
        amp = MOTION["amplitude_tail"] * L * u ** MOTION["amplitude_pow"]
        slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": u / MOTION["wavelength"], "tilt": -math.atan(slope), "hinge": (1.0, 0.0, 0.0)}
    return out


EXPRESSES = ("Time", "Jade")
RECIPE = [
    ({"part": "giant_axolotl_crown"}, "Time", "Jade"),     # the crown it never outgrows (neoteny): Time
    ({"part": "giant_axolotl_tip"}, "Charge", "Ruby"),     # the stings
    ({"part": "giant_axolotl_fore"}, "Mass", "Gold"),      # the limbs it walks the lake bed on
    ({"part": "giant_axolotl_hind"}, "Mass", "Gold"),
    ({"part": "giant_axolotl_trunk"}, "Time", "Jade"),     # the body that regrows: Time, true science
    ({"id": r"tail([13579]|1[135])$"}, "Space", "Blue"),   # the fin's reach
    ({"part": "giant_axolotl_tail"}, "Charge", "Ruby"),
]
