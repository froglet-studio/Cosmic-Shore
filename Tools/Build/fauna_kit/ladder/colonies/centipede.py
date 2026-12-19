"""Giant centipede (Giant: 20 to 30 crystals): a redheaded Scolopendra: a flat head shield, two great venom claws
that close like tongs, two long jointed feelers, a long flat trunk of plates each with one pair of long curved
limbs, and two spined prongs trailing from the tail.

THE REAL ANIMAL: Scolopendra (heros, gigantea): 21 to 23 trunk segments, each a flat plate with ONE pair of legs that
splay wide and curve back; the first trunk segment's legs are the forcipules, venom claws curled round under the
head; antennae of 17 to 20 articles held forward in a V; the last pair of legs long, thick, spined and held straight
back (a second "head"). S. heros is the redheaded centipede: red head, dark banded trunk, yellow legs, red tail end.
A child draws: a long flat stick with a comb of curved legs out both sides, feelers at the front, pincers at the
front and two prongs at the back.
THE HYPERSEA'S: one member a crystal: the head shield, the claws (one member, two sickles, set facing back so their
wire reaches forward round the head), two feelers of two reaches each, 23 trunk plates with their limb pair, and the
tail with its prongs: 30 at the top. N = 2 everywhere, and every limb lies in the trunk's own plane, so from above
(or below: there is no up) it is the centipede a child draws.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the comb of long curved legs (centipede_seg, 23 of them); the
pincers and feelers at the front (centipede_fang, centipede_antenna, on centipede_head); the two prongs at the tail
(centipede_tail).
EXAGGERATED (Garrett, 2026-12-13: "make the awesome parts that distinguish a silhouette more awesome"): the limbs
reach 3.5 times the plate's half-width (a real leg about 1.5); the claws reach a head and a half ahead and wrap the
head into a ring; each feeler runs about a third of the trunk (about twice the real share); the prongs four plates
long (about two). The trunk, the plates and the head stay plain.

WHAT WITHERS (ORDER): trunk plates first, spread evenly along the body (the first and last plates last), 23 -> 13 by
20 crystals; plates again, 13 -> 4 by 11 crystals (head, claws, two whole feelers, four plates, prongs: a short
centipede is still a centipede); then the feelers' outer reaches; plates 4 -> 1; the feelers; the last plate; the prongs; the
claws; the head is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 3.4                      # a Giant's member scale (the siphonophore's): about a cell long at 30 crystals with its feelers
NS = 23                      # trunk plates (Scolopendra's 21 to 23 leg-bearing segments, less the forcipular one)
ANT = 4.6                    # a feeler reach's scale
ANT_WAY = ((0.5, 0.32, 0.8), (0.68, 0.3, 0.67))   # (and lifted off the limbs' plane, one feeler each way: N = 2, no up)   # a feeler's two reaches: forward and out, then splaying wider (a V)
FANG = 1.2                   # the claws' scale over the head's (exaggerated: a ring wider than the shield)
FANG_BACK = 10.0             # how far behind the head's crystal the claws' crystal sits (head units): under the shield


def seg_scale(j):
    """A plate's scale by its place: one size from end to end, as a Scolopendra's trunk is nearly even (and plates of
    one size keep their limbs parallel, so no limb crosses its neighbour's when plates wither out of the middle)."""
    return S


def _even_order():
    """Every plate in the order it withers, so whatever is left stays spread evenly (the dragon's rule): each step takes
    the plate whose going moves the others least from their first share of the way; the end plates go last."""
    left, out = list(range(1, NS + 1)), []
    late = {1: 2, NS: 2}
    while len(left) > 1:
        best = None
        for j in left:
            rest = [k for k in left if k != j]
            m = len(rest) - 1
            dev = max(abs((r / m if m else 0.0) - (k - 1) / (NS - 1)) for r, k in enumerate(rest))
            key = (late.get(j, 0), round(dev, 9), -j)
            if best is None or key < best[0]:
                best = (key, j)
        left.remove(best[1])
        out.append(f"s{best[1]}")
    out.append(f"s{left[0]}")
    return out


def _order():
    plates = _even_order()
    o = plates[:10]                       # 30 -> 20: 13 plates left
    o += plates[10:19]                    # 20 -> 11: 4 plates left, the feelers still whole (the shape it is hurt to)
    o += ["a0_2", "a1_2"]                 # 11 -> 9: the feelers' outer reaches
    o += plates[19:22]                    # 9 -> 6: one plate left
    o += ["a0_1", "a1_1"]                 # 6 -> 4: the feelers
    o += plates[22:]                      # 4 -> 3
    o += ["tail", "fang"]                 # 3 -> 1: the head is the last
    return o


ORDER = _order()
assert len(ORDER) == 29 and len(set(ORDER)) == 29, (len(ORDER), len(set(ORDER)))

# How it moves (science, with chosen numbers). A centipede walks by a METACHRONAL wave: each leg steps a fixed beat
# after the leg behind it, so waves of stepping run from the tail to the head, and the two legs of one segment step in
# antiphase (Manton 1965, J. Linn. Soc. Zool. 45:251, the centipede gaits; from memory, not looked up). At speed
# Scolopendra's trunk also bends side to side in a travelling wave (Anderson, Shultz and Jayne 1995, J. Exp. Biol.
# 198:1185, Scolopendra heros). One station gets ONE sine, so the plate and its pair of limbs move as one: each plate
# sways across (its x, the limbs' plane) and YAWS about the plane's normal (y) a quarter cycle off, so one limb swings
# forward as its partner swings back (the antiphase pair), and with lag growing toward the HEAD the wave runs tail to
# head. Numbers CHOSEN: 1.2 Hz (a slow giant); a wave spans 6 plates (408 u); the sway is 16 u, and the yaw is the
# wave's own slope, atan(2 pi 16 / 408) = 0.24 rad (14 degrees), so the plates stay joined as they turn and a limb's
# tip strides about 40 u fore and aft. The head, claws and feelers ride the first plate's beat (the feelers sway
# with it, rigid); the tail rides the last. A limb cannot step out of its plate's beat (one sine a station): the
# stride is the plate's turn, not a leg's own swing.
WAVE_PLATES = 6.0
SWAY = 16.0
MOTION = {"kind": "wave", "frequency_hz": 1.2, "squeeze_share": 0.5,
          "body": {"chain": "trunk", "sway_u": SWAY, "wavelength_plates": WAVE_PLATES, "runs": "tail to head (metachronal)",
                   "formula": "every plate sways across by SWAY sin(2 pi (f t - lag)), lag = (trunk length - distance from the head) / wavelength, so the wave runs forward; it yaws about the colony's y by atan(2 pi SWAY / wavelength) cos(...): one limb of the pair forward as the other goes back"},
          "source": "Manton 1965 (metachronal waves run tail to head in centipedes; legs of a pair in antiphase); Anderson, Shultz and Jayne 1995 (lateral undulation in Scolopendra heros); 1.2 Hz, 6 plates a wave and 16 u sway chosen"}

COLONY = {"name": "Giant centipede", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "whale",
          "premise": "A redheaded giant centipede of many crystals: venom claws that close like tongs, long feelers, a comb of long curved limbs and two prongs at the tail.",
          "science": "A metachronal wave of stepping runs tail to head, the two limbs of a plate in antiphase (Manton 1965); the trunk sways in step (Anderson, Shultz and Jayne 1995). 1.2 Hz, chosen.",
          "motion": MOTION}

BACK = (0.0, 0.0, -1.0)
ROLL = 22.0                  # degrees each plate is rolled, odd plates one way and even the other, by place (chosen)
SIDE = (1.0, 0.0, 0.0)       # every member's x is the colony's x: the limbs' plane is the x-z plane


def layout(c):
    have = set(ORDER[29 - (c - 1):]) if c > 1 else set()
    items = [("head", "centipede_head", "head", S)]
    for j in range(1, NS + 1):
        if f"s{j}" in have:
            items.append((f"s{j}", "centipede_seg", "body", seg_scale(j)))
    if "tail" in have:
        last = max([j for j in range(1, NS + 1) if f"s{j}" in have] or [NS])
        items.append(("tail", "centipede_tail", "tail", seg_scale(last)))
    out = CO.chain(items, back=BACK, side=SIDE, name="trunk")
    for st in out:                           # odd plates rolled one way, even the other: from the side and ahead the limbs
        if st["part"] == "centipede_seg":   # stand out above and below, an X, as a real pair arches to the ground
            j = int(st["id"][1:])
            a = math.radians(ROLL * (1.0 if j % 2 else -1.0))
            st["q"] = CO.quat_facing((0.0, 0.0, 1.0), (math.cos(a), math.sin(a), 0.0))
    if "fang" in have:                       # the claws: facing back from inside the shield's rear, so they reach forward round it
        fang = CO.chain([("fang", "centipede_fang", "claw", round(S * FANG, 4))], start=(0.0, 0.0, -FANG_BACK * S), back=(0.0, 0.0, 1.0), side=SIDE,
                        name="claws")[0]
        out.append(fang)
    hs = S
    for k, sx in enumerate((1.0, -1.0)):     # the feelers: from the shield's front corners, forward and out in a V
        n = sum(1 for i in (1, 2) if f"a{k}_{i}" in have)
        if not n:
            continue
        wy = [(sx * ANT_WAY[0][0], sx * ANT_WAY[0][1], ANT_WAY[0][2]), (sx * ANT_WAY[1][0], sx * ANT_WAY[1][1], ANT_WAY[1][2])]
        its = [(f"a{k}_{i}", "centipede_antenna", "feeler", ANT) for i in range(1, n + 1)]
        out += CO.chain(its, start=(sx * 9.0 * hs, 0.0, 6.0 * hs), back=lambda i, wy=wy: wy[i], side=(0.0, 1.0, 0.0),
                        name=f"feeler{k}", first_at_start=False)
    return out


TILT_SIGN = -1.0


def motion(c, sts):
    """Each station's share of the wave (colony.MOTION_FORMULA): plates sway across and yaw, lag growing toward the
    head so the wave runs tail to head; the head, claws and feelers ride the first plate's beat, the tail the last."""
    trunk = [st for st in sts if st["chain"] == "trunk"]
    wl = WAVE_PLATES * 20.0 * S
    tilt = TILT_SIGN * math.atan(2 * math.pi * SWAY / wl)
    total = math.dist(trunk[0]["p"], trunk[-1]["p"]) if len(trunk) > 1 else 0.0
    out, along = {}, 0.0
    for i, st in enumerate(trunk):
        if i:
            along += math.dist(trunk[i - 1]["p"], st["p"])
        out[st["id"]] = {"a": (SWAY, 0.0, 0.0), "lag": (total - along) / wl, "tilt": tilt, "hinge": (0.0, 1.0, 0.0)}
    head = out[trunk[0]["id"]]
    for st in sts:
        if st["chain"] != "trunk":
            out[st["id"]] = {"a": head["a"], "lag": head["lag"]}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). The redheaded centipede's pattern:
# a red head and tail end, a trunk of gold plates banded with jade, gold limbs. First match wins.
EXPRESSES = ("Time", "Gold")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "centipede_head"}, "Mass", "Ruby"),          # the head shield: armour, red (the redheaded centipede)
    ({"part": "centipede_fang"}, "Charge", "Ruby"),        # the venom claws: Charge, red
    ({"part": "centipede_antenna"}, "Space", "Gold"),      # the feelers: reach
    ({"part": "centipede_tail"}, "Charge", "Ruby"),        # the spined prongs: they grip and fend, red at the tail end
    ({"id": "s(1|4|7|10|13|16|19|22)"}, "Mass", "Jade"),   # every third plate is a jade armour band
    ({"part": "centipede_seg"}, "Time", "Gold"),           # the stepping plates: Time, gold
]
