"""King crab (Kaiju: 50 to 100 crystals), "Crimson Regent": a king crab wider than three cells: a broad, spiny,
heart-shaped shell, two heavy unequal claws held forward, and six long jointed legs splayed wide, arching up to their
knees and down to pointed feet.

THE REAL ANIMAL: Paralithodes camtschaticus, the red king crab. Its carapace is wider behind than in front, the two
hind (branchial) lobes swelling either side of the raised middle, so from above it is heart shaped with its point at
the rostrum; it is covered in stout spines. King crabs are not true crabs (they are anomurans, kin of the hermit
crabs): only three pairs of walking legs show, the fourth is small and tucked under the shell, and the claws are
unequal, the right (the crusher) the bigger. Legs span up to about 1.8 m (Stevens 2014, King Crabs of the World, CRC;
from memory, not looked up). A child draws: a round spiky shell, two big pincers in front, and long bent legs out to
the sides.
THE HYPERSEA'S: one member a crystal, 100 at its top: the shell as two great teardrop lobes from one front point (the
heart and its notch), the raised middle (boss) between them and the rostrum ahead; ten marginal spines round the rim;
the crusher (an arm of 3 reaches, a palm of 3 beads, the pincer) and the picker (an arm of 4 reaches, a palm of 2, a
smaller pincer); six legs of 12 reaches each: the merus (4), the carpus (2), the propodus (5) and the pointed dactyl.
Only three pairs of legs, as the real animal shows: that is what tells a king crab from a true crab.

EXAGGERATED (chosen): the spines (long thorns standing out of the heart's outline, in the shell's plane); the legs (each
longer than the shell is wide, so the span is near four times the shell's width: the real one is about two and a half);
the crusher's palm, nearly as wide as a shell lobe. Everything else is plain.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the spiky heart (king_crab_lobe x2, king_crab_boss, king_crab_rostrum,
king_crab_spine); the two big unequal pincers (king_crab_limb arms, king_crab_palm, king_crab_chela); the long bent legs
(king_crab_limb reaches turned by their place, king_crab_dactyl feet).

WHAT WITHERS (ORDER): the legs a reach at a time, round and round, from the shin, then the thigh, keeping a thigh, a knee
and the pointed foot (which draws in), so a leg always bends and ends in a point; then the marginal spines, front to back; then the claws' wrists and outer palm beads with
the legs' knees. At 30 it is still a king crab: the whole heart (lobes, boss, rostrum), a crusher with a two-bead palm
and a picker, and six legs of a thigh, a knee and a foot. Then the legs, the arms, the palms, the pincers, the rostrum, the
boss; the two lobes (the heart) are the last, lobe0 last of all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
LOBE, BOSS, ROSTRUM, SPINE = K * 7.5, K * 7.5, K * 4.5, K * 4.6   # scales (chosen)
SPLAY = 16.0                     # degrees each lobe turns out from straight ahead: the heart's two lobes and its notch
FRONT_Z, POINT_X = 1100.0, 120.0   # where the two lobes' points meet (the heart's point), and how far apart
BOSS_AT = (0.0, 0.0, 420.0)

# the legs: 12 reaches; segment of each reach, its scale and its way (out, up) by place (chosen)
SEG = ["m", "m", "m", "m", "c", "c", "p", "p", "p", "p", "p", "d"]
LEG_S = [3.1, 3.1, 3.05, 3.0, 2.6, 2.55, 2.3, 2.25, 2.2, 2.15, 2.1, 2.3]
LEG_UP = [0.52, 0.5, 0.48, 0.46, -0.05, -0.08, -0.72, -0.74, -0.76, -0.78, -0.8, -1.3]
LEG_RAKE_GROW = [0.0, 0.0, 0.0, 0.0, 0.55, 0.55, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]   # the knee turns the lower leg fore or aft
LEG_ROOT_Z = [-33.0, -20.0, -7.0]      # each pair's root along its lobe (local z: the lobe runs 8 ahead to 52 behind)
LEG_AIM = [32.0, 2.0, -30.0]           # each pair's aim from straight out, toward the head (+) or tail (-), degrees
LEG_KNEE = [34.0, 16.0, -30.0]         # and the extra turn below the knee
LEGS = range(6)                        # leg k: pair k // 2, side + for even k

# the claws: (arm reaches, palm beads, chela scale, palm scale, arm scale); the crusher is the right claw (-x)
CLAW = {0: dict(side=-1.0, arm=3, palm=3, chela=K * 4.4, palm_s=K * 3.8, arm_s=K * 3.0),
        1: dict(side=1.0, arm=4, palm=2, chela=K * 3.2, palm_s=K * 2.9, arm_s=K * 2.5)}
ARM_WAY = [(0.75, 0.05, 0.66), (0.45, 0.05, 0.9), (0.1, 0.0, 1.0), (-0.1, 0.0, 1.0)]   # out, up, fore, by place
PALM_WAY = (-0.18, 0.0, 1.0)
CHELA_WAY = (-0.32, 0.0, 1.0)
CHELA_ROLL = 0.6

# marginal spines: (lobe local z, forward tilt toward the head) on each lobe, front to back
SPINES = [(-26.5, 0.15), (-13.5, -0.05), (1.5, -0.6), (5.0, -1.1), (7.4, -2.2)]


def _order():
    legs = [0, 5, 2, 3, 1, 4]
    o = []
    for r in (10, 9, 8, 7, 5, 3, 2):                                       # 100 -> 58: the legs shorten, keeping a knee and a foot
        o += [f"l{k}_{r}" for k in legs]
    o += [f"sp{k}_{j}" for j in (0, 1, 2, 3) for k in (0, 1)]              # 58 -> 50: the marginal spines, front to back
    o += ["sp0_4", "sp1_4", "a1_4", "a0_3"]                                # 50 -> 46
    o += [f"l{k}_6" for k in legs]                                         # 46 -> 40
    o += ["a1_3", "a0_2", "h1_2", "h0_3"]                                  # 40 -> 36
    o += [f"l{k}_1" for k in legs]                                         # 36 -> 30: a king crab still (thigh, knee, foot)
    o += [f"l{k}_4" for k in legs]                                         # 30 -> 24
    o += ["a1_2", "h0_2"]                                                  # 24 -> 22
    o += [f"l{k}_11" for k in legs]                                        # 22 -> 16: the feet
    o += [f"l{k}_0" for k in legs]                                         # 16 -> 10
    o += ["a1_1", "a0_1", "h1_1", "h0_1", "c1", "c0", "rostrum", "boss", "lobe1"]   # 10 -> 1: the heart is the last
    return o


ORDER = _order()
ALL = set(ORDER) | {"lobe0"}
assert len(ORDER) == 99 and len(set(ORDER)) == 99, (len(ORDER), len(set(ORDER)))

# How it moves. Crabs walk with their legs in two alternating sets, so that about half the feet are down at any time
# (an alternating tetrapod or tripod-like gait), each leg a little behind the one before it on the same side; the
# claws are held ahead and lift and open as it goes (from memory, not looked up: the crab walking literature of
# Clarac and colleagues). The numbers are CHOSEN: a kaiju walks slowly, 0.28 Hz; a foot swings fore and aft 0.2 of a
# reach, more toward the foot; the claws sway in and out half a cycle apart; the shell rides level.
MOTION = {"kind": "gait", "frequency_hz": 0.28, "squeeze_share": 0.5,
          "legs": {"chains": "leg*", "gait": "two alternating sets: L1 R2 L3, then R1 L2 R3", "amplitude_of_reach": 0.2, "lag_per_pair": 0.1,
                   "formula": "a reach at share u along its leg swings fore and aft by 0.2 * 40 * scale * u sin(2 pi (f t - lag)); lag 0.5 for the other set plus 0.1 a pair"},
          "claws": {"chains": "claw*", "amplitude_of_reach": 0.06, "formula": "each claw's members sway in and out together, more toward the pincer; the two claws half a cycle apart"},
          "source": "crab walking in two alternating leg sets (from memory, not looked up); the rate and amplitudes are chosen"}

COLONY = {"name": "Crimson Regent", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "octopus",
          "premise": "A king crab wider than three cells: a broad spiny heart of a shell, a great crusher claw and a lesser one held forward, and six long jointed legs splayed wide.",
          "science": "Paralithodes camtschaticus: a heart-shaped spiny carapace, unequal claws (the right the crusher), only three pairs of walking legs showing. It walks with its legs in two alternating sets (rate chosen).",
          "motion": MOTION}


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _lobe(k):
    """Lobe k's station pieces: (crystal, rotation matrix, forward, outward x sign). k = 0 is +x."""
    sx = 1.0 if k == 0 else -1.0
    a = math.radians(SPLAY)
    b = (-sx * math.sin(a), 0.0, math.cos(a))           # from its crystal (at the heart's hind lobe) to the heart's point
    rear = CO.load_part("king_crab_lobe")["rear"]
    tip = (sx * POINT_X, 0.0, FRONT_Z)
    p = tuple(tip[i] - b[i] * rear * LOBE for i in range(3))
    fwd = tuple(-v for v in b)
    q = CO.quat_facing(fwd, (1.0, 0.0, 0.0))
    return p, q, CO.quat_matrix(q), sx


def _at(p, m, s, local):
    return tuple(p[i] + s * sum(m[i][j] * local[j] for j in range(3)) for i in range(3))


def _width(zl):
    import importlib
    return importlib.import_module("king_crab_lobe").width(zl)


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("lobe0")
    out = []

    def put(mid, part, role, p, fwd, s, chain, side=(1.0, 0.0, 0.0)):
        out.append({"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in p], "q": CO.quat_facing(fwd, side),
                    "s": round(s, 4), "chain": chain, "u": 0.0})

    lobes = {k: _lobe(k) for k in (0, 1)}
    for k in (0, 1):
        if f"lobe{k}" in have:
            p, q, m, sx = lobes[k]
            out.append({"id": f"lobe{k}", "part": "king_crab_lobe", "role": "head" if k == 0 else "body", "p": [round(v, 2) for v in p],
                        "q": q, "s": round(LOBE, 4), "chain": f"lobe{k}", "u": 0.0})
    if "boss" in have:
        put("boss", "king_crab_boss", "body", BOSS_AT, (0.0, 0.0, 1.0), BOSS, "boss")
    if "rostrum" in have:
        put("rostrum", "king_crab_rostrum", "head", (0.0, 0.0, FRONT_Z + 40.0), (0.0, 0.0, -1.0), ROSTRUM, "rostrum")
    # the marginal spines: crystal on the lobe's rim, facing in, the thorn standing out of the outline
    for k in (0, 1):
        p, q, m, sx = lobes[k]
        for j, (zl, tilt) in enumerate(SPINES):
            if f"sp{k}_{j}" not in have:
                continue
            w = _width(zl)
            xl = w * (1.0 if sx * m[0][0] > 0 else -1.0)             # the outer rim: the side away from the midline
            base = _at(p, m, LOBE, (xl * 0.96, 0.0, zl))
            outw = _norm((sx, 0.0, tilt))
            put(f"sp{k}_{j}", "king_crab_spine", "body", base, tuple(-v for v in outw), SPINE, f"spine{k}")
    # the legs: from under each lobe's rim, out and up to the knee, down to a pointed foot
    for k in LEGS:
        pair, sx = k // 2, (1.0 if k % 2 == 0 else -1.0)
        p, q, m, _ = lobes[0 if sx > 0 else 1]
        zl = LEG_ROOT_Z[pair]
        xl = _width(zl) * (1.0 if sx * m[0][0] > 0 else -1.0)
        start = _at(p, m, LOBE, (xl * 0.98, 0.0, zl))
        its, ways = [], []
        for r in range(12):
            mid = f"l{k}_{r}"
            if mid not in have:
                continue
            part = "king_crab_dactyl" if r == 11 else "king_crab_limb"
            its.append((mid, part, "tail" if r == 11 else "limb", round(K * LEG_S[r], 4)))
            aim = math.radians(LEG_AIM[pair] + LEG_KNEE[pair] * LEG_RAKE_GROW[r])
            up = LEG_UP[r]
            if r == 11 and its[:-1] and int(its[-2][0].split("_")[1]) < 4:      # a foot on a stub: it turns down less, so it clears the stub
                up = -0.35
            ways.append(_norm((sx * math.cos(aim), up, math.sin(aim))))
        if its:
            out += CO.chain(its, start=start, back=lambda i, w=ways: w[i], side=(0.0, 1.0, 0.0), name=f"leg{k}", first_at_start=False)
    # the claws: from the shell's front corners, out and forward to an elbow, in to the palm and the pincer
    for k, cl in CLAW.items():
        sx = cl["side"]
        its, ways = [], []
        for r in range(1, cl["arm"] + 1):
            if f"a{k}_{r}" in have:
                its.append((f"a{k}_{r}", "king_crab_limb", "limb", round(cl["arm_s"], 4)))
                w = ARM_WAY[r - 1]
                ways.append(_norm((w[0] * sx, w[1], w[2])))
        for r in range(1, cl["palm"] + 1):
            if f"h{k}_{r}" in have:
                its.append((f"h{k}_{r}", "king_crab_palm", "limb", round(cl["palm_s"], 4)))
                ways.append(_norm((PALM_WAY[0] * sx, PALM_WAY[1], PALM_WAY[2])))
        if f"c{k}" in have:
            its.append((f"c{k}", "king_crab_chela", "claw", round(cl["chela"], 4)))
            ways.append(_norm((CHELA_WAY[0] * sx, CHELA_WAY[1], CHELA_WAY[2])))
        if its and not any(i[0].startswith("a") for i in its):   # no arm left: the palm and pincer point out and ahead from the shell
            ways = [_norm((0.9 * sx, 0.0, 0.45))] * len(its)
        if its:
            p, q, m, _ = lobes[0 if sx > 0 else 1]
            zl = -44.0
            xl = _width(zl) * (1.0 if sx * m[0][0] > 0 else -1.0)
            start = _at(p, m, LOBE, (xl * 0.85, 0.0, zl))
            out += CO.chain(its, start=start, back=lambda i, w=ways: w[i], side=_norm((1.0, CHELA_ROLL * sx, 0.0)),
                            name=f"claw{k}", first_at_start=False)
    return out


def motion(c, sts):
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    for name, ch in chains.items():
        if name.startswith("leg"):
            k = int(name[3:])
            pair, side = k // 2, k % 2
            lag = (0.5 if (pair + side) % 2 else 0.0) + MOTION["legs"]["lag_per_pair"] * pair
            for i, st in enumerate(ch):
                u = (i + 1) / len(ch)
                amp = MOTION["legs"]["amplitude_of_reach"] * 40.0 * st["s"] * u
                out[st["id"]] = {"a": (0.0, 0.0, amp), "lag": lag}
        elif name.startswith("claw"):
            k = int(name[4:])
            sx = CLAW[k]["side"]
            for i, st in enumerate(ch):
                u = (i + 1) / len(ch)
                amp = MOTION["claws"]["amplitude_of_reach"] * 40.0 * st["s"] * u
                out[st["id"]] = {"a": (sx * amp, 0.0, 0.0), "lag": 0.5 * k}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Mass", "Ruby")        # its largest element share and its largest domain share
RECIPE = [
    ({"part": "king_crab_chela"}, "Charge", "Ruby"),     # the pincers: they crush, and their points sting
    ({"part": "king_crab_spine"}, "Charge", "Ruby"),     # the marginal spines
    ({"part": "king_crab_dactyl"}, "Charge", "Gold"),    # the pointed feet
    ({"part": "king_crab_rostrum"}, "Space", "Jade"),    # the brow and its stalked bulbs: where it looks
    ({"part": "king_crab_lobe"}, "Mass", "Ruby"),        # the heavy red shell
    ({"part": "king_crab_boss"}, "Mass", "Ruby"),
    ({"part": "king_crab_palm"}, "Mass", "Ruby"),        # the crushing palms
    ({"id": "a[01]_[0-9]"}, "Mass", "Gold"),             # the claw arms
    ({"id": "l[0-9]_[0-3]"}, "Mass", "Ruby"),            # the legs' heavy upper reaches (the merus)
    ({"id": "l[0-9]_[4-7]"}, "Time", "Blue"),            # the striding knees and shins
    ({"part": "king_crab_limb"}, "Space", "Jade"),       # the reaching lower legs
]
