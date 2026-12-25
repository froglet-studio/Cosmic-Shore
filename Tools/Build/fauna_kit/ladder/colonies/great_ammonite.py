"""Aeon Spiral, the great ammonite (Kaiju: 50 to 100 crystals): a flat, ribbed, many-whorled shell coiled in one plane, wider than
two cells, with a head in its mouth that looks out of it with two great round eyes, and ten arms streaming behind
it like a comet's tail as it jets shell-first.

THE REAL ANIMAL: ammonites (Ammonoidea, Devonian to the end of the Cretaceous) were cephalopods in a planispiral
chambered shell. The evolute forms (serpenticones such as Dactylioceras) coil so loosely that every whorl shows
from the side, the whorl widening by a constant ratio a turn (Raup 1966, J. Paleontol. 40:1178: the whorl expansion
rate W, under 2 for a serpenticone; the figure we use, 1.8, is chosen inside that range), and strong ribs cross each
whorl. The largest, Parapuzosia seppenradensis, reached about 1.8 m across (from memory, not looked up). The soft
body is never preserved whole: it is reconstructed as a cephalopod's, a head in the aperture with eyes, a ring of
arms (ten, by the coleoids) and a beak (the aptychus is its jaw). It swam as the nautilus does, by jets from a
funnel, shell first, the arms trailing (Jacobs and Chamberlain 1996, in Ammonoid Paleobiology, Plenum; from memory).
A child draws: a flat spiral shell with lines across it, two big eyes looking out of its mouth, wiggly tentacles.

THE HYPERSEA'S: ONE PLANE, like a fossil on a slab: the coil lies in the side view's plane. 69 chambers
(parts/great_ammonite_whorl.py), each one crystal, laid along a logarithmic spiral by the shell's own law, each
turned 27 degrees and scaled 1.8^(27/360) from the one inside it: five whorls and a sliver, every one showing, each
crossed by 54 raised ribs a turn and a keel blade round its rim. In the mouth (pointing back, at the bottom of the
coil) the head (parts/great_ammonite_head.py): two great ring eyes on its flanks and the beak's sting. Behind it ten
arms of three reaches (parts/great_ammonite_arm.py), each on its own ray of a fan in the shell's plane, so none
crosses another from the side. EXAGGERATED: the coil (many more whorls showing than a nautilus, the ribs standing
proud), the eyes (half the aperture), the arms (longer than the shell is wide). It travels shell first (+z).

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the ribbed spiral (69 whorl members); the eyes looking out of the
mouth (the head); the tentacles (30 arm members).

WHAT WITHERS (ORDER): the arms' outer reaches first; then the coil unwinds from its centre (the innermost, smallest
chambers go first, so what is left is still a coil, only younger); then the arms' middle reaches. At 50 crystals it
is 29 chambers (two whorls and a bit), ten arms of two reaches, the head; at 31, 20 chambers (a whorl and a half),
ten arm stubs, the head with its eyes: an ammonite still. Below that, more chambers, the arms, the last chambers;
the head is the last.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
W = 1.8                               # the whorl expansion rate a turn (Raup's W; chosen inside a serpenticone's range)
B = math.log(W) / (2 * math.pi)       # r = r0 e^(b theta)
STEP = math.radians(27.0)             # each chamber turned this far from the one inside it (chosen: 13.3 a whorl)
CHAMBERS = 69
S_OUT = 20.0 * K                      # the body chamber's scale (chosen): the shell some 6,000 u across, 2.5 cells
CENTRE = 30.0 + 8.4 + 3.6             # GreatAmmoniteWhorl.CENTRE: its crystal stands this far out from the coil's centre at scale 1
RC = 30.0                             # GreatAmmoniteWhorl.RC
END = math.radians(90.0)              # the aperture: where the body chamber's tube ends, at the bottom of the coil, facing back (-z)
HEAD = 1.0 * S_OUT
ARM_RING = 6.0                        # GreatAmmoniteHead.ARM_RING
ARMS, REACHES = 10, 3
ARM_S, ARM_TAPER = 4.6 * K, 0.84      # an arm's first reach and how each reach after it shrinks (chosen)
ROOT = [90.0 + 36.0 * k for k in range(ARMS)]     # degrees round the head's rear ring where each arm roots (a ring of ten)
CURVE = [1.0, 0.6, 0.3]               # each reach's share of its arm's fan angle: the arms spread from the mouth, then stream back together
SPLAY = 8.0                           # degrees an arm leans out from the ring's axis at its root, by its place on the ring


def _fan(k):
    """Degrees an arm's first reach tilts toward the coil (+) or away from it (-): set by where it roots on the ring,
    the two arms that root at one height a little apart, so every ray stands clear from the side (a comet's tail)."""
    a = math.radians(ROOT[k])
    return 36.0 * math.sin(a) - 14.0 + (7.0 if math.cos(a) > 1e-6 else -7.0 if math.cos(a) < -1e-6 else 0.0)


ROUND = [0, 9, 4, 5, 2, 7, 1, 8, 3, 6]  # the arms take turns to shorten: the outermost rays first, then the middle


def _order():
    o = [f"a{k}_3" for k in ROUND]                       # 100 -> 90: the arms' tips
    o += [f"ch{i}" for i in range(1, 50)]                 # 90 -> 41: the coil unwinds from its centre
    o += [f"a{k}_2" for k in ROUND]                       # 41 -> 31
    o += [f"ch{i}" for i in range(50, 60)]                # 31 -> 21
    o += [f"a{k}_1" for k in ROUND]                       # 21 -> 11
    o += [f"ch{i}" for i in range(60, 70)]                # 11 -> 1: the head is the last
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99

# How it moves (science, and what is chosen). As the nautilus does (Chamberlain 1987), an ammonite jetted by
# squeezing its mantle cavity through the funnel; the arms trail. So: the head's collar squeezes across its own axis
# (a quick squeeze over the first 0.3 of a cycle, a slow refill: the pump), the shell stays rigid (the colony is
# carried forward as a whole, which the formula does not draw), and each jet runs down the ten arms as a travelling
# wave across the fan's plane. The arms are SOLVED JOINT BY JOINT (brief_colony.md): each reach turns about its own
# crystal by a tilt that grows toward the tip and runs 0.3 of a cycle later each reach, and its crystal heaves by
# exactly what keeps its front on the tail of the reach before it (the first reach pivots on the head's ring).
# A kaiju's cycle is slow: 0.2 Hz (chosen, as the kraken's).
MOTION = {"kind": "jet", "frequency_hz": 0.2, "squeeze_share": 0.3, "collar_squeeze": 0.84,
          "arms": {"tilt": [0.07, 0.12, 0.18], "lag_per_reach": 0.3},
          "formula": "head: sq = (1, collar_squeeze); shell: still; arm reach j: tilt phasor T_j = tilt_j e^(-2 pi i (0.3 j)), heave phasor A_j = tail_(j-1) - front_j T_j, tail_j = A_j - rear_j T_j (tail_0 = 0: the head's ring)",
          "source": "Chamberlain 1987 (Locomotion of Nautilus, in Saunders and Landman, Nautilus, Plenum) and Jacobs and Chamberlain 1996 (Buoyancy and hydrodynamics in ammonoids, in Ammonoid Paleobiology, Plenum); amplitudes and frequency chosen"}

COLONY = {"name": "Aeon Spiral", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "giant_squid",
          "premise": "An ammonite wider than two cells: a flat, ribbed, many-whorled shell coiled in one plane, two great eyes looking out of its mouth and ten arms streaming behind like a comet's tail.",
          "science": "A planispiral evolute shell (a serpenticone) whose whorls widen by a constant ratio a turn (Raup 1966), ribbed and keeled; jet propulsion shell-first as in the nautilus (Chamberlain 1987).",
          "motion": MOTION}


def _dir(th):
    """Out from the coil's centre at spiral angle th: the coil lies in the side view's plane (y, z), the aperture below."""
    return (0.0, -math.sin(th), math.cos(th))


def _arm_way(k):
    """The way each reach of arm k trails: back, tilted by its share of the arm's fan in the shell's plane, and out of
    that plane by the splay toward its side of the ring."""
    a = math.radians(ROOT[k])

    def back(i):
        f = math.radians(_fan(k) * CURVE[min(i, len(CURVE) - 1)])
        x = math.radians(SPLAY * CURVE[min(i, len(CURVE) - 1)]) * math.cos(a)
        return (math.sin(x), math.sin(f) * math.cos(x), -math.cos(f) * math.cos(x))
    return back


def _all():
    out = {}
    th_last = END - STEP / 2
    for i in range(1, CHAMBERS + 1):
        th = th_last - STEP * (CHAMBERS - i)
        s = S_OUT * math.exp(-B * (th_last - th))
        d = _dir(th)
        out[f"ch{i}"] = {"id": f"ch{i}", "part": "great_ammonite_whorl", "role": "shell", "p": [round(CENTRE * s * v, 2) for v in d],
                         "q": CO.quat_facing(d, (1.0, 0.0, 0.0)), "s": round(s, 4), "chain": "shell", "u": round((i - 1) / (CHAMBERS - 1), 4)}
    mouth = [RC * S_OUT * v for v in _dir(END)]
    head = CO.load_part("great_ammonite_head")
    hz = mouth[2] + head["nest"] * HEAD
    out["head"] = {"id": "head", "part": "great_ammonite_head", "role": "head", "p": [0.0, round(mouth[1], 2), round(hz, 2)],
                   "q": CO.quat_facing((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)), "s": round(HEAD, 4), "chain": "head", "u": 0.0}
    rear_z = hz - head["rear"] * HEAD
    for k in range(ARMS):
        a = math.radians(ROOT[k])
        start = (ARM_RING * HEAD * math.cos(a), mouth[1] + ARM_RING * HEAD * math.sin(a), rear_z)
        items = [(f"a{k}_{i}", "great_ammonite_arm", "limb", round(ARM_S * ARM_TAPER ** (i - 1), 4)) for i in range(1, REACHES + 1)]
        for st in CO.chain(items, start=start, back=_arm_way(k), side=(0.0, 1.0, 0.0), name=f"arm{k}", first_at_start=False):
            out[st["id"]] = st
    return out


ALL = _all()


def layout(c):
    keep = ["head"] + ORDER[::-1]
    return [dict(ALL[k], p=list(ALL[k]["p"])) for k in keep[:max(0, min(c, len(keep)))]]


def motion(c, sts):
    """Each station's share of the jet (colony.MOTION_FORMULA): the collar's squeeze, and the arms' travelling wave
    solved joint by joint with complex phasors (Im of phasor * e^(2 pi i f t) is the motion)."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    arms = MOTION["arms"]
    for name, ch in chains.items():
        if name == "head":
            out[ch[0]["id"]] = {"sq": (1.0, MOTION["collar_squeeze"]), "lag": 0.0}
        elif name.startswith("arm"):
            tail = 0j
            for j, st in enumerate(ch):
                part = CO.load_part(st["part"])
                front, rear = (part["front"] - part["nest"]) * st["s"], part["rear"] * st["s"]
                T = arms["tilt"][min(j, len(arms["tilt"]) - 1)] * cmath.exp(-2j * math.pi * arms["lag_per_reach"] * j)
                A = tail - front * T
                tail = A - rear * T
                m = CO.quat_matrix(st["q"])
                across = (m[0][0], m[1][0], m[2][0])
                hinge = (m[0][1], m[1][1], m[2][1])
                out[st["id"]] = {"a": tuple(v * abs(A) for v in across), "lag": (-cmath.phase(A) / (2 * math.pi)) % 1.0 if abs(A) > 1e-9 else 0.0,
                                 "tilt": abs(T), "tilt_lag": (0.25 - cmath.phase(T) / (2 * math.pi)) % 1.0, "hinge": hinge}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
# Time leads: the coil is the shell's clock (one chamber laid down per growth step: the spiral is growth in time) and
# the jet is quick; Gold leads: the shell, the colour of an ammonite's nacre and of the pyrite that fossilises it.
# Mass: the body chamber, the armour it lives in. Charge: the arms that grasp. Space: the head, its eyes on far things.
EXPRESSES = ("Time", "Gold")
RECIPE = [
    ({"id": "ch(6[0-9])"}, "Mass", "Gold"),           # the body chamber and the whorl behind it: armour
    ({"id": "ch\\d*[02468]$"}, "Time", "Ruby"),       # the coil: the ribs banded ...
    ({"part": "great_ammonite_whorl"}, "Time", "Gold"),   # ... gold and rust
    ({"part": "great_ammonite_head"}, "Space", "Blue"),
    ({"id": "a\\d_1"}, "Charge", "Jade"),             # the arms: grasp
    ({"part": "great_ammonite_arm"}, "Charge", "Gold"),
]
