"""Scorpion (Kaiju: 50 to 100 crystals): a scorpion longer than three cells: two huge pincers on long arms reaching
far ahead, a flat armoured body, eight arched legs, and a tall segmented tail that curls up over its back to a fat
venom bulb and a needle that hangs poised over its head.

THE REAL ANIMAL: a scorpion's body is the prosoma (under one shield, the carapace) and the mesosoma (seven
overlapping plates); behind them the metasoma, the "tail": five ring segments and the telson (a venom bulb, the
vesicle, and its needle, the aculeus). The prosoma carries the small pincer jaws (chelicerae), two pedipalps (long
arms ending in the great pincers, the chelae) and eight walking legs of seven segments. Under the second mesosomal
segment hang the pectines, a pair of combs that sweep the ground and taste it (Polis 1990, The Biology of
Scorpions, Stanford; from memory, not looked up). A child draws: two big pincers in front, a long body with lots of
legs, and a tail that curls up over the back with a stinger.
THE HYPERSEA'S: one member a crystal, 100 at its top: the carapace (2 plates) and the mesosoma (7), the tail (5
segments of 4 beads each, waisted at every joint, the beads growing toward the end as segment V is the longest), the
bulb and the needle; two arms of 5 reaches, a hand of 3 swelling beads and the pincer; the chelicerae; two combs; 8
legs of 6 reaches, each arching up to its knee and down to its foot. At 4.97 times a member's own size (the worm
colony's Kaiju scale) and the body's own multipliers it is more than three cells long.

EXAGGERATED (Garrett, 2026-12-13: "make the awesome parts that distinguish a silhouette more awesome"): the pincers
(a hand of three full-bellied manus beads nested into ONE swollen palm, 3.6 times a member, and a pincer 5.0 times a
member whose fingers splay outward to a gape wider than they are long, rolled 37 degrees so it reads from the side too,
on arms as long as the body);
the tail (taller than the body is long, arching through 178 degrees so ONE teardrop bulb and its needle hang over the
carapace: the last bead before the telson is a plain segment, so the telson never reads as two bulbs);
the legs arching up to a knee above the back and bowing fore and aft reach by reach; the body plates deep enough to
read from the side. The chelicerae grow out of the carapace's front, never ahead of it. Everything else is plain.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the pincers (scorpion_limb arms, scorpion_manus hands,
scorpion_chela); the tail curling over with its stinger (scorpion_knob beads, their ways set by their place along the
arch, scorpion_sting); the flat body with eight legs (scorpion_plate, scorpion_limb legs).

WHAT WITHERS (ORDER): the legs from their feet, round and round; a bead from each tail segment (the segments stay
five, each a bead shorter); the arms from their wrists (the hand and pincer stay and draw in); the combs, a hand bead,
the narrow last plate. At 31 it is still a scorpion: carapace and seven plates, five tail segments of one bead, the
bulb and needle, two arms of two reaches with a one-bead hand and the great pincer, eight leg stubs. Then the legs,
the arms, the tail's segments, the plates (only once the tail's beads are gone, so the tail never jumps); the
pincers, the needle and the bulb are the last to go, and the carapace is the last of all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
BODY = 2.3                                     # the body's scale over a member's own (chosen)
PLATE = {"p0": 0.86, "p1": 0.96, "m1": 1.04, "m2": 1.10, "m3": 1.14, "m4": 1.14, "m5": 1.08, "m6": 0.96, "m7": 0.62}
PLATES = ["p0", "p1"] + [f"m{j}" for j in range(1, 8)]
TAIL = 1.75                                    # a tail bead's scale (chosen): the tail is thick and tall
SEG_GROW = [0.86, 0.92, 0.98, 1.05, 1.14]      # segment I to V: segment V is the longest (science), so the tail swells to the bulb
BEAD = [0.80, 1.0, 1.0, 0.86]                  # a bead's scale by its place in its segment: waisted at each joint
BULB, NEEDLE = 2.3, 2.9                         # the last plain bead (the "bulb" member, segment-sized) and the telson: one fat teardrop bulb and its long needle
ARC0, ARC1 = 38.0, 216.0                       # degrees the tail turns, from up-and-back at its root to forward-and-down at the needle
LIMB, LEG_TAPER = 1.85, 0.94                   # a leg reach's scale at its root, and each next reach's share
ARM = [2.1, 2.1, 2.1, 2.1, 2.1]              # an arm's reaches, root to wrist (EXAGGERATED: the arms are longer than the body)
HAND = [3.2, 3.6, 3.5]                       # the hand's three beads, swelling (EXAGGERATED)
CHELA, CHELICERA, COMB = 5.0, 1.0, 1.5

LEGS_AT = ["p0", "p1", "m1", "m2"]             # the plates the four leg pairs grow from (in the animal, all from the prosoma)
RAKE = [0.65, 0.25, -0.2, -0.6]                # how far each pair reaches fore (+) or aft (-)
LEG_SWEEP = [0.2, 0.45, 0.8, 1.0, 1.2, 1.5]   # the rake grows reach by reach, so from above each leg bows fore or aft like a real scorpion's (chosen)
LEG_WAY = [(0.8, 0.55), (0.85, 0.1), (0.55, -0.6), (0.4, -0.85), (0.35, -0.9), (0.55, -0.7)]   # out, up per reach: up to the knee, then down to the foot
ARM_WAY = [(0.75, 0.12, 0.55), (0.55, 0.12, 0.85), (0.2, 0.08, 1.0), (-0.12, 0.04, 1.0), (-0.22, 0.0, 1.0)]   # out, up, fore per reach: an elbow out, then in
HAND_WAY = (0.0, 0.0, 1.0)

LEGS = range(8)
CHELA_ROLL = 0.75                              # the pincer's gape rolled 37 degrees out of level, so it reads from the side as well as from above (chosen)
REAR_Z = -2400.0                               # where the last plate ends: the tail's root never moves                                # leg k: pair k // 2, side + for even k


def _order():
    """Every member but p0 (the carapace's front), in the order it withers (first to go first)."""
    legs = [0, 7, 2, 5, 1, 6, 3, 4]
    o = []
    o += [f"l{k}_6" for k in legs]                                           # 100 -> 92: the feet
    o += [f"l{k}_5" for k in legs]                                           # 92 -> 84
    o += [f"t{s}_4" for s in (5, 4, 3, 2, 1)]                                # 84 -> 79: each tail segment a bead shorter
    o += ["a0_5", "a1_5"]                                                    # 79 -> 77: the wrists
    o += [f"l{k}_4" for k in legs]                                           # 77 -> 69
    o += [f"t{s}_3" for s in (5, 4, 3, 2, 1)]                                # 69 -> 64
    o += ["a0_4", "a1_4"]                                                    # 64 -> 62
    o += [f"l{k}_3" for k in legs]                                           # 62 -> 54
    o += ["comb0", "comb1", "h0_3", "h1_3"]                                  # 54 -> 50
    o += ["a0_3", "a1_3", "m7"]                                              # 50 -> 47
    o += [f"t{s}_2" for s in (5, 4, 3, 2, 1)]                                # 47 -> 42
    o += [f"l{k}_2" for k in legs]                                           # 42 -> 34
    o += ["h0_2", "h1_2", "chel"]                                            # 34 -> 31: a scorpion still
    o += [f"l{k}_1" for k in legs]                                           # 31 -> 23
    o += ["h0_1", "h1_1", "a0_2", "a1_2", "a0_1", "a1_1"]                    # 23 -> 17
    o += [f"t{s}_1" for s in (5, 4, 3, 2, 1)]                                # 17 -> 12
    o += ["m6", "m5", "m4", "m3", "m2", "m1"]                                # 12 -> 6
    o += ["c0", "c1", "needle", "bulb", "p1"]                                # 6 -> 1: the carapace is the last
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99, (len(ORDER), len(set(ORDER)))

# How it moves (science). A scorpion walks on eight legs in an alternating tetrapod gait: legs L1, R2, L3, R4 step
# together, then R1, L2, R3, L4, so four feet are always down; each leg steps a little after the one in front of it
# on the same side (Root and Bowerman 1978, Intra-appendage movements during walking in the scorpion Hadrurus
# arizonensis, Comp. Biochem. Physiol. 59A:49; from memory, not looked up). The tail is held arched and sways a little
# as it walks, the needle poised; the pincers are held out ahead, opening and closing. The numbers are CHOSEN: a kaiju
# walks slowly, 0.3 Hz; a foot swings fore and aft 0.18 of a reach; the tail sways side to side 0.025 of the body's
# length, a wave running from its root to the needle; the pincers sway on their arms, half a cycle from each other.
MOTION = {"kind": "gait", "frequency_hz": 0.3, "squeeze_share": 0.5,
          "legs": {"chains": "leg*", "gait": "alternating tetrapod: L1 R2 L3 R4, then R1 L2 R3 L4", "amplitude_of_reach": 0.18,
                   "lag_per_pair": 0.12,
                   "formula": "a reach at share u along its leg swings fore and aft by 0.18 * reach * u sin(2 pi (f t - lag)); lag = 0.5 for the other tetrapod plus 0.12 a pair"},
          "tail": {"chain": "tail", "amplitude_of_length": 0.025, "lag_over_chain": 0.35,
                   "formula": "a bead at share u along the tail sways across (the colony's x) by 0.025 * body length * u^1.5, a beat later the further along; it turns about its own up to lie along the sway"},
          "arms": {"chains": "arm*", "amplitude_of_reach": 0.08, "formula": "each arm's reaches sway in and out together, more toward the pincer; the two arms half a cycle apart"},
          "source": "Root and Bowerman 1978 (the alternating tetrapod gait of scorpions, from memory, not looked up); the rate and amplitudes are chosen"}

COLONY = {"name": "Scorpion", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "lionsmane",
          "premise": "A scorpion longer than three cells: two huge pincers on long arms reaching ahead, eight arched legs, and a tall five-segmented tail curling over its back to a fat bulb and a poised needle.",
          "science": "The scorpion's plan: carapace, seven plates, a five-segment tail and the telson; chelicerae, two chelate pedipalps, eight legs, the pectines. It walks in an alternating tetrapod gait (Root and Bowerman 1978; rate chosen).",
          "motion": MOTION}


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def tail_way(u):
    """The way a tail bead trails out of the colony's +z travel, set by its share u of the way along the arch (0 at
    the root, 1 at the needle): up and back at the root, over the top, forward and down at the needle."""
    th = math.radians(ARC0 + (ARC1 - ARC0) * u)
    return (0.0, math.sin(th), -math.cos(th))


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("p0")
    # the body: carapace and mesosoma, straight back
    items = [(k, "scorpion_plate", "head" if k == "p0" else "body", round(K * BODY * PLATE[k], 4)) for k in PLATES if k in have]
    out = CO.chain(items, name="body")
    by = {st["id"]: st for st in out}
    # the tail: from the last plate's rear, its ways set by place along the arch
    segs = []
    for s in range(1, 6):
        for b in range(1, 5):
            if f"t{s}_{b}" in have:
                segs.append((f"t{s}_{b}", "scorpion_knob", "body", round(K * TAIL * SEG_GROW[s - 1] * BEAD[b - 1], 4)))
    if "bulb" in have:
        segs.append(("bulb", "scorpion_knob", "body", round(K * BULB, 4)))
    if "needle" in have:
        segs.append(("needle", "scorpion_sting", "tail", round(K * NEEDLE, 4)))
    if segs:
        n = len(segs)
        last = out[-1]
        span = min(1.0, (n - 1) / 8.0)                          # a short tail (under nine beads) arches less, so it never folds onto the body
        ways = [tail_way(span * i / max(1, n - 1)) for i in range(n)]
        out += CO.chain(segs, start=tuple(CO.tail_point(last)), back=lambda i: ways[i], side=(1.0, 0.0, 0.0), name="tail", first_at_start=False)
    head = by["p0"]
    hs = head["s"]
    front_z = head["p"][2] + 2.0 * hs
    # the arms: from the carapace's front corners, out and forward to an elbow, then in to the hand and the pincer
    for k, sx in enumerate((1.0, -1.0)):
        its = [(f"a{k}_{i}", "scorpion_limb", "limb", round(K * ARM[i - 1], 4)) for i in range(1, 6) if f"a{k}_{i}" in have]
        ways = [_norm((ARM_WAY[i][0] * sx, ARM_WAY[i][1], ARM_WAY[i][2])) for i in range(len(its))]
        bare = len(its) <= 1                                          # no arm left: the hand and pincer splay out from the carapace
        hand = [(f"h{k}_{i}", "scorpion_manus", "limb", round(K * HAND[i - 1], 4)) for i in range(1, 4) if f"h{k}_{i}" in have]
        its += hand
        hw = _norm((0.6 * sx, 0.0, 0.8)) if bare else _norm((HAND_WAY[0] * sx, HAND_WAY[1], HAND_WAY[2]))
        ways += [hw] * len(hand)
        if f"c{k}" in have:
            its.append((f"c{k}", "scorpion_chela", "claw", round(K * CHELA, 4)))
            ways.append(hw if bare else _norm((0.12 * sx, 0.0, 1.0)))
        if its:
            start = (sx * 26.0 * hs, 0.0, front_z - 6.0 * hs)
            out += CO.chain(its, start=start, back=lambda i, w=ways: w[i], side=_norm((1.0, CHELA_ROLL * sx, 0.0)),
                            name=f"arm{k}", first_at_start=False)
    if "chel" in have:                                         # the chelicerae: a small pincer at the carapace's front
        out += CO.chain([("chel", "scorpion_chela", "claw", round(K * CHELICERA, 4))], start=(0.0, 0.0, front_z - 14.0 * hs), back=(0.0, 0.0, 1.0),
                        side=(1.0, 0.0, 0.0), name="chel", first_at_start=False)
    # the legs: a pair off each of four plates, out to the knee above the back, down to the foot
    for k in LEGS:
        pair, sx = k // 2, (1.0 if k % 2 == 0 else -1.0)
        root = by.get(LEGS_AT[pair])
        its = [(f"l{k}_{i}", "scorpion_limb", "limb", round(K * LIMB * LEG_TAPER ** (i - 1), 4)) for i in range(1, 7) if f"l{k}_{i}" in have]
        if not its or root is None:
            continue
        rs = root["s"]
        start = (sx * 30.0 * rs, -2.0 * rs, root["p"][2] - 12.0 * rs)
        ways = [_norm((LEG_WAY[i][0] * sx, LEG_WAY[i][1], RAKE[pair] * LEG_SWEEP[i])) for i in range(len(its))]
        out += CO.chain(its, start=start, back=lambda i, w=ways: w[i], side=(0.0, 1.0, 0.0), name=f"leg{k}", first_at_start=False)
    # the pectines: under the second plate of the mesosoma, swept back, out and down
    m = by.get("m2") or by.get("m1")
    for k, sx in enumerate((1.0, -1.0)):
        if f"comb{k}" in have and m is not None:
            ms = m["s"]
            out += CO.chain([(f"comb{k}", "scorpion_comb", "limb", round(K * COMB, 4))], start=(sx * 6.0 * ms, -8.0 * ms, m["p"][2] - 4.0 * ms),
                            back=_norm((0.55 * sx, -0.55, -0.6)), side=(0.0, 1.0, 0.0), name=f"comb{k}", first_at_start=False)
    return out


def _frame(st):
    m = CO.quat_matrix(st["q"])
    return [m[i][0] for i in range(3)], [m[i][1] for i in range(3)], [m[i][2] for i in range(3)]


def motion(c, sts):
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    body = chains.get("body", [])
    blen = math.dist(body[0]["p"], CO.tail_point(body[-1])) if body else 1.0
    for name, ch in chains.items():
        if name.startswith("leg"):
            k = int(name[3:])
            pair, side = k // 2, k % 2
            lag = (0.5 if (pair + side) % 2 else 0.0) + MOTION["legs"]["lag_per_pair"] * pair
            for i, st in enumerate(ch):
                u = (i + 1) / len(ch)
                amp = MOTION["legs"]["amplitude_of_reach"] * 40.0 * st["s"] * u
                out[st["id"]] = {"a": (0.0, 0.0, amp), "lag": lag}
        elif name == "tail":
            t = MOTION["tail"]
            for st in ch:
                u = st["u"]
                amp = t["amplitude_of_length"] * blen * u ** 1.5
                out[st["id"]] = {"a": (amp, 0.0, 0.0), "lag": t["lag_over_chain"] * u}
        elif name.startswith("arm"):
            k = int(name[3:])
            sx = 1.0 if k == 0 else -1.0
            for i, st in enumerate(ch):
                u = (i + 1) / len(ch)
                amp = MOTION["arms"]["amplitude_of_reach"] * 40.0 * st["s"] * u
                out[st["id"]] = {"a": (sx * amp, 0.0, 0.0), "lag": 0.5 * k}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Charge", "Gold")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "scorpion_chela"}, "Charge", "Ruby"),     # the pincers and the chelicerae: claws, tipped red
    ({"part": "scorpion_sting"}, "Charge", "Ruby"),     # the needle: venom
    ({"id": "bulb"}, "Charge", "Ruby"),                 # the venom bulb
    ({"id": "h[01]_[0-9]"}, "Charge", "Gold"),          # the hands that crush
    ({"id": "t[0-9]_[0-9]"}, "Charge", "Gold"),         # the tail that strikes: gold
    ({"id": "a[01]_[0-9]"}, "Charge", "Gold"),          # the pedipalps: the weapon arms
    ({"part": "scorpion_comb"}, "Space", "Jade"),       # the combs that taste the ground
    ({"part": "scorpion_plate"}, "Mass", "Ruby"),       # the armoured body: red-brown plates
    ({"id": "l[0-9]_[12]"}, "Mass", "Gold"),            # the legs' armoured upper reaches, gold
    ({"id": "l[0-9]_3"}, "Mass", "Ruby"),               # a red band at the knee
    ({"id": "l[0-9]_[45]"}, "Time", "Blue"),            # the striding lower legs, banded blue
    ({"part": "scorpion_limb"}, "Time", "Ruby"),        # the feet, red-tipped
]
