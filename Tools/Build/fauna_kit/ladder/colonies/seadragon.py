"""Leafy seadragon (Big: 3 to 10 crystals): a long tube snout, a bony S of rings sprouting great branched leaves
from every part, and a tail that curls under.

THE REAL ANIMAL: Phycodurus eques, a seahorse-family fish of southern Australia's kelp: a body of bony rings in an S,
a long tubular snout it sips mysids through, and leaf-like skin lobes on spines all over its head, trunk and tail.
The leaves are CAMOUFLAGE, not fins: it drifts like weed and moves by two nearly invisible fins (a dorsal and two
pectorals, rippling ~10 beats a second; from memory, not looked up). Its tail cannot grasp like a seahorse's.
A child draws: a seahorse with leaves sticking out all over; the long straw of a snout; a curled tail.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the long straw snout on a horse's head (seadragon_head, the snout
exaggerated to the length of the skull and crown); leaves everywhere (seadragon_seg: every ring grows two branched
four-lobed leaves (forking twice, lobes on alternate sides like an oak leaf) about four times its own radius, exaggerated about three times; the trunk rings are rolled 0, +55
and -55 degrees about their axes by place, the neck and the curl 90, so the leaves fan out on every side and never
stack, and the curl's line stays clean from the side); the upright S with the
curled tail (the rings' ways are set by PLACE, as the dragon's are: the head level, the neck arching down, the
trunk bulging forward then swinging back; the tail rings (seadragon_tail, slim, small leaflets) each turn
further than the one before, so they curl forward and up whatever is left; seadragon_tip is the last whorl and the sting).
Not the kaiju dragon: that is a long level S of many rings; this is short, upright and leafy.

WHAT WITHERS (ORDER): the outermost tail rings first (the tip closes up the curl), then the trunk from its rear,
then the neck; at 3 crystals it is head, one leafy trunk ring and the curled tip (the seahorse outline); at 2 the
head and the tip; at 1 the head alone, snout and crown.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

# every member by its place, head first: (id, part, scale, turn in degrees, roll in degrees). A member trails at its
# predecessor's way plus its own TURN, in the side plane (0 straight back, 90 straight down, 180 forward, 270 up), so
# the S and the curl are there at rest and a shorter seadragon is the same S drawn with fewer rings (the curl stays a
# curl when rings go). The roll turns a member about its own axis so its leaves fan out of the side plane.
BODY = [
    ("head", "seadragon_head", 2.3, 0.0, 50.0),
    ("neck", "seadragon_seg", 1.9, 72.0, 90.0),
    ("t1", "seadragon_seg", 2.2, 50.0, 0.0),
    ("t2", "seadragon_seg", 2.25, -24.0, 55.0),
    ("t3", "seadragon_seg", 2.05, -46.0, -55.0),
    ("k1", "seadragon_tail", 1.9, -30.0, 0.0),
    ("k2", "seadragon_tail", 1.6, 33.0, 90.0),
    ("k3", "seadragon_tail", 1.35, 55.0, 90.0),
    ("k4", "seadragon_tail", 1.15, 60.0, 90.0),
    ("tip", "seadragon_tip", 1.0, 60.0, 90.0),
]
CURL = ("k2", "k3", "k4", "tip")
PLACE_WAY = {}
_w = 0.0
for _b in BODY:
    _w += _b[3]
    PLACE_WAY[_b[0]] = _w
ORDER = ["k4", "k3", "k2", "k1", "t3", "t2", "neck", "t1", "tip"]       # what withers, 10 -> 1: the head is the last
assert sorted(ORDER + ["head"]) == sorted(b[0] for b in BODY)

# How it moves (science, with chosen numbers). A leafy seadragon hardly bends its body: it hangs in the kelp and drifts
# with the swell, steering by its clear dorsal and pectoral fins, while its leaves waft (each leaf limb's own sway).
# So the colony moves as ONE piece: every member rides the same slow swell (the same heave, the same phase), so no
# joint ever opens (measured: the worst joint gap moving equals the gap at rest, 0 u). A wave down the body was tried
# (heave growing to the tail, tilted along the wave): it opened joints by 9 u, and the real animal does not swim that
# way. Numbers chosen: 0.2 Hz (a swell's period of about 5 s); the swell carries it 0.04 of its height fore and aft
# and 0.02 up and down.
MOTION = {"kind": "drift", "frequency_hz": 0.2, "squeeze_share": 0.5, "surge": 0.04, "heave": 0.02,
          "formula": "every member: p + (0, heave * H, surge * H) * sin(2 pi f t), H the body's height at rest; no lag, no tilt (one rigid drift); the leaves waft by their limbs' own sway",
          "source": "chosen numbers (a swell's ~5 s period); the seadragon drifts with the weed and steers by clear dorsal and pectoral fins (Phycodurus eques; from memory, not looked up)"}

COLONY = {"name": "Leafy seadragon", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "tadpole",
          "premise": "A leafy seadragon of many crystals: a long tube snout, an upright S of bony rings sprouting great branched leaves, a tail curled under.",
          "science": "The leaves are camouflage, not fins: it drifts with the swell as one piece (0.2 Hz, chosen) and steers by tiny clear fins; its leaves waft.",
          "motion": MOTION}


def _way(deg):
    a = math.radians(deg)
    return (0.0, -math.sin(a), -math.cos(a))


def _side(back, roll):
    """The member's x: the colony's x turned `roll` degrees about the member's axis."""
    f = [-c for c in back]
    u = CO._cross(f, [1.0, 0.0, 0.0])
    r = math.radians(roll)
    return [math.cos(r) * 1.0 + math.sin(r) * u[0], math.sin(r) * u[1], math.sin(r) * u[2]]


def members(c):
    gone = set(ORDER[:10 - c])
    return [b for b in BODY if b[0] not in gone]


def layout(c):
    ms = members(c)
    ways, w = [], 0.0
    for m in ms:                       # the trunk's ways come from PLACE (a ring that withers hands its turn on); the curl's are relative
        w = (w + m[3]) if m[0] in CURL else PLACE_WAY[m[0]]
        ways.append(w)
    items = [(mid, part, "head" if mid == "head" else ("tail" if mid == "tip" else "body"), s) for mid, part, s, _, _ in ms]
    out = CO.chain(items, back=lambda i: _way(ways[i]), name="spine")
    for st, m, w in zip(out, ms, ways):
        back = _way(w)
        st["q"] = CO.quat_facing([-c for c in back], _side(back, m[4]))
    return out


def motion(c, sts):
    """Every member rides the same swell: one rigid drift, so no joint opens."""
    ys = [st["p"][1] for st in sts]
    H = max(60.0, max(ys) - min(ys) + 60.0)
    a = (0.0, MOTION["heave"] * H, MOTION["surge"] * H)
    return {st["id"]: {"a": a, "lag": 0.0} for st in sts}


EXPRESSES = ("Space", "Ruby")
# Space (the leaves, membranes everywhere) leads, Charge (the sipping snout's strike, the spines that hold the leaves,
# the sting) second; painted like the animal: a ruby body with jade on the head and neck, gold and blue bands in the tail.
RECIPE = [
    ({"id": "head"}, "Charge", "Jade"),
    ({"id": "tip"}, "Charge", "Ruby"),
    ({"id": "neck"}, "Space", "Jade"),
    ({"id": "t1"}, "Space", "Ruby"),
    ({"id": "t2"}, "Space", "Ruby"),
    ({"id": "t3"}, "Charge", "Ruby"),
    ({"id": "k1"}, "Space", "Gold"),
    ({"id": "k2"}, "Time", "Jade"),
    ({"id": "k3"}, "Mass", "Blue"),
    ({"id": "k4"}, "Space", "Ruby"),
]
