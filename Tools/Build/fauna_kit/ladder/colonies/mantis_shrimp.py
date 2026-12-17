"""Mantis shrimp (Big: 3 to 10 crystals): a peacock mantis shrimp: a long carapace with two eyes on tall stalks, two
huge raptorial arms folded and cocked beneath it, a segmented abdomen and a broad tail fan.

THE REAL ANIMAL: Odontodactylus scyllarus, a stomatopod: a carapace over the fore-body, mobile stalked compound eyes,
the second thoracic limbs grown into raptorial clubs folded like pocket knives under the head, a six-segment abdomen
and the telson and uropods spread as a fan. A child draws: a shrimp with two boxing-glove fists held up under its
face and two eyes on sticks.
THE HYPERSEA'S: ten crystals: the shell (carapace), the stalks (both eyes on one member, turned to stand off the
shell's nose), an arm (merus) and a club on each side, three abdominal rings and the fan.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the two cocked fists (mantis_shrimp_arm + mantis_shrimp_club, each
side a two-member chain folded like a jackknife); the eyes on sticks (mantis_shrimp_stalks); the segmented tail with
its fan (mantis_shrimp_seg x 3, mantis_shrimp_fan).
EXAGGERATED: the clubs (each fist about as wide as the shell, the whole arm longer than the shell; a real club is a
fraction of the carapace), the eyestalks (a third taller, orbs twice as fat), and the fan (as wide as the shell is
long). The body between stays plain.

WHAT WITHERS (ORDER): the abdomen from its rear ring forward (the fan follows it in), then the fan; then the arms'
beams, so each club hangs half-folded off its shoulder; then the clubs. The eyes on their stalks are the last thing
the shell loses. So at 4 it is the head of a mantis shrimp (shell, eyes, two fists), at 3 (its floor) the eyes and
one cocked fist, at 2 (one above hurt_to) the shell with its eyes on stalks, and at 1 the shell alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

SHELL, STALKS, ARM, CLUB, FAN = 2.6, 2.1, 2.3, 2.9, 2.6
SEGS = [2.7, 2.55, 2.35]                        # each abdominal ring's scale by its place: it tapers to the fan
CURL = {"shell": 0.0, "seg1": 4.0, "seg2": 9.0, "seg3": 15.0, "fan": 22.0}   # degrees each spine member's way dips below level, by its place: the tail curls a little, so the fan shows from the side
ORDER = ["seg3", "seg2", "seg1", "fan", "arm1", "arm0", "club1", "club0"]      # what withers, first to last (10 -> 2)
ALL = ["shell", "stalks"] + ORDER[::-1]
ARM_WAY = (0.3, -0.62, 0.72)                    # a beam's way off the shoulder: forward, down and a little out
CLUB_WAY = (0.1, 0.1, -0.99)                  # the club folded back beneath the beam: the jackknife
SHOULDER = (24.0, -26.0, 10.0)                   # where an arm roots, in the colony's frame (x mirrored per side)
ARM_ROLL = 30.0                                 # degrees each beam is rolled about its own axis, mirrored per side
STALK_AT = (0.0, 22.0, 24.0)                    # the stalks' crystal, in the shell's nose
STALK_WAY = (0.0, -0.88, -0.48)                 # the stalks' member travels down into the shell, so its stalks stand up and lean forward

COCK = 0.1           # radians each folded arm swings about its shoulder, fore and aft (chosen)
SWIVEL = 0.22        # radians the eyestalks swivel about the vertical (chosen; real stomatopod eyes scan independently)

# How it moves (science). The animal's own power stroke is the strike: Patek, Korff and Caldwell (2004, Nature
# 428:819) measured the peacock mantis shrimp's club at peak speeds of about 23 m/s, accelerations near 10^5 m/s^2,
# the whole strike over in under 3 ms, with cavitation bubbles collapsing on the target. Cruising, a stomatopod swims
# with its pleopods (the paddles under the abdomen) beating in a metachronal wave tail to head (from memory, not
# looked up; no frequency is taken from it). The colony cannot strike in
# 3 ms on the page, so it shows the swim and the cock: a wave runs tail to head down the abdomen and fan at 1.2 Hz
# (chosen), each ring heaving 0.05 L at the fan falling to 0 at the shell; each folded arm swings about its shoulder
# as one rigid jackknife (COCK radians, chosen), the club riding the beam's elbow, as if loading the saddle; the
# eyestalks swivel (SWIVEL radians, chosen). One station gets one sine, so the club cannot open out of the fold.
MOTION = {"kind": "wave", "frequency_hz": 1.2, "squeeze_share": 0.4,
          "body": {"chain": "spine", "amplitude_tail": 0.05, "runs": "tail to head", "wavelength": 1.2,
                   "formula": "y(u, t) = 0.05 L u^2 sin(2 pi (f t + u / 1.2)), u = a ring's share along the body from the shell; it tilts to lie along the wave"},
          "arms": {"chains": "arm*", "cock_rad": COCK, "formula": "each beam tilts by COCK cos(2 pi x) about the axis square to it and to x, at its shoulder crystal; its club rides the elbow (a = COCK (hinge x elbow offset), a quarter cycle later in lag) and tilts the same, so the folded arm swings as one piece"},
          "stalks": {"swivel_rad": SWIVEL, "formula": "the stalks member tilts by SWIVEL cos(2 pi x) about the colony's y: the eyes look left and right"},
          "strike": {"speed_m_s": 23.0, "acceleration_m_s2": 1.0e5, "duration_ms": 3.0, "note": "the real strike, too fast to draw; quoted, not animated"},
          "source": "Patek, Korff and Caldwell 2004, Deadly strike mechanism of a mantis shrimp, Nature 428:819 (the strike); the swim's numbers chosen"}

COLONY = {"name": "Mantis shrimp", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "tadpole",
          "premise": "A peacock mantis shrimp of many crystals: two fists cocked under a shield, two eyes on stalks, a ringed tail and a fan.",
          "science": "The club strikes at about 23 m/s, fast enough to boil the water into cavitation bubbles (Patek et al. 2004, Nature 428:819).",
          "motion": MOTION}


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def ways_arm(sx):
    return _norm((sx * ARM_WAY[0], ARM_WAY[1], ARM_WAY[2]))


def have(c):
    """The ids a mantis shrimp of c crystals has."""
    return set(ALL[:c])


def layout(c):
    h = have(c)
    items = [("shell", "mantis_shrimp_shell", "head", SHELL)]
    for i, s in enumerate(SEGS):
        if f"seg{i + 1}" in h:
            items.append((f"seg{i + 1}", "mantis_shrimp_seg", "body", s))
    if "fan" in h:
        items.append(("fan", "mantis_shrimp_fan", "tail", FAN))
    ways = [(0.0, -math.sin(math.radians(CURL[it[0]])), -math.cos(math.radians(CURL[it[0]]))) for it in items]
    out = CO.chain(items, back=lambda i: ways[i], name="spine")
    if "stalks" in h:
        out.append({"id": "stalks", "part": "mantis_shrimp_stalks", "role": "sense", "p": [round(v, 2) for v in STALK_AT],
                    "q": CO.quat_facing(_norm(STALK_WAY), (1.0, 0.0, 0.0)), "s": STALKS, "chain": "stalks", "u": 0.0})
    for k, sx in enumerate((1.0, -1.0)):
        its, ways = [], []
        if f"arm{k}" in h:
            its.append((f"arm{k}", "mantis_shrimp_arm", "limb", ARM))
            ways.append(_norm((sx * ARM_WAY[0], ARM_WAY[1], ARM_WAY[2])))
        if f"club{k}" in h:
            its.append((f"club{k}", "mantis_shrimp_club", "claw", CLUB))
            ways.append(_norm((sx * CLUB_WAY[0], CLUB_WAY[1], CLUB_WAY[2])))
        if not its:
            continue
        start = (sx * SHOULDER[0], SHOULDER[1], SHOULDER[2])
        if f"arm{k}" not in h:          # the beam has withered: the club hangs where the beam's middle was, still folded
            reach = 0.5 * CO.load_part("mantis_shrimp_arm")["rear"] * ARM
            start = tuple(start[i] + ways_arm(sx)[i] * reach for i in range(3))
        ch = CO.chain(its, start=start, back=lambda i, w=ways: w[i], side=(sx, 0.0, 0.0), lap=-0.08, name=f"arm{k}", first_at_start=False)
        for st in ch:                   # the beam's three ridges turned so the two sides mirror each other
            if st["part"] == "mantis_shrimp_arm":
                st["q"] = [round(v, 5) for v in CO._qmul(st["q"], CO._axis_quat((0.0, 0.0, 1.0), math.radians(sx * ARM_ROLL)))]
        out += ch
    return out


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def motion(c, sts):
    """Each station's numbers for colony.MOTION_FORMULA: the abdomen's wave, the arms' cock, the eyes' swivel."""
    out = {}
    spine = [st for st in sts if st["chain"] == "spine"]
    front = spine[0]["p"][2] + CO.load_part(spine[0]["part"])["front"] * spine[0]["s"]
    L = max(1.0, front - CO.tail_point(spine[-1])[2])
    wl = MOTION["body"]["wavelength"]
    for st in spine:
        part = CO.load_part(st["part"])
        u = min(1.0, (front - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L)
        amp = MOTION["body"]["amplitude_tail"] * L * u * u if st["id"] != "shell" else 0.0
        slope = amp * 2 * math.pi / (wl * L)
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": -u / wl, "tilt": math.atan(slope), "hinge": (1.0, 0.0, 0.0)}
    by = {st["id"]: st for st in sts}
    for k in (0, 1):
        arm, club = by.get(f"arm{k}"), by.get(f"club{k}")
        lag = 0.25 * k                     # the two arms cock a quarter beat apart
        if arm is not None:
            m = CO.quat_matrix(arm["q"])
            f = (m[0][2], m[1][2], m[2][2])
            h = _norm(_cross(f, (1.0, 0.0, 0.0)))
            out[arm["id"]] = {"a": (0.0, 0.0, 0.0), "lag": lag, "tilt": COCK, "hinge": h}
            if club is not None:
                r = [club["p"][i] - arm["p"][i] for i in range(3)]
                d = _cross(h, r)
                out[club["id"]] = {"a": tuple(COCK * v for v in d), "lag": lag - 0.25, "tilt": COCK, "hinge": h}
        elif club is not None:
            out[club["id"]] = {"a": (0.0, 0.0, 0.0), "lag": lag, "tilt": 0.5 * COCK, "hinge": (1.0, 0.0, 0.0)}
    if "stalks" in by:
        out["stalks"] = {"a": (0.0, 0.0, 0.0), "lag": 0.1, "tilt": SWIVEL, "hinge": (0.0, 1.0, 0.0)}
    return out


EXPRESSES = ("Charge", "Jade")
RECIPE = [
    ({"part": "mantis_shrimp_shell"}, "Mass", "Jade"),       # the carapace: armour, the body's green
    ({"part": "mantis_shrimp_stalks"}, "Space", "Gold"),     # the eyes on their stalks: reach and sight
    ({"part": "mantis_shrimp_arm"}, "Charge", "Jade"),       # the spined beams: Charge, green like the body
    ({"part": "mantis_shrimp_club"}, "Charge", "Ruby"),      # the clubs: the strike; the peacock's red fists
    ({"id": "seg2"}, "Time", "Ruby"),                        # a red band across the middle of the tail
    ({"part": "mantis_shrimp_seg"}, "Time", "Jade"),         # the abdomen: the flick that drives it
    ({"part": "mantis_shrimp_fan"}, "Space", "Blue"),        # the fan: spread blades, ringed in blue
]
