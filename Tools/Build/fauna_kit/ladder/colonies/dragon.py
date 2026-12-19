"""Dragon (Kaiju: 50 to 100 crystals): an eastern dragon, a lung, that swims through open space as a dragon dance
moves on its poles: a long body in great S-curves, a head with antlers, whiskers and a mane, four small clawed
limbs and a flame-like tail tuft.

THE REAL ANIMAL: none, on purpose. The studio's rule is that each thing is true science or strikingly aphysical,
never "almost real"; this one is BONKERS: a creature of story that moves like the dance made to honour it. A child
draws: a long snaking body in big S-curves, a head with antlers and long whiskers, a mane, four small clawed limbs,
a tufted tail.
THE HYPERSEA'S: one member a crystal, 100 at its top: the head (jaws ahead), two antlers, two whiskers of two reaches
each, the mane, 79 ridged body rings strung along a great S (the S is in the rings' own ways, so it is there at
rest), four limbs of two reaches and a claw (a third and two thirds of the way along), and the tail tuft. N = 4
about each ring's own axis, so its crest stands on every side: a dragon from any view.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the S (the rings, dragon_seg, their ways set by place); the head
with antlers and whiskers (dragon_head, dragon_antler, dragon_whisker, dragon_mane); four short clawed limbs and a
flame at the tail (dragon_limb, dragon_claw, dragon_tuft).

WHAT WITHERS (ORDER): body rings spread evenly along the body (each step takes the ring whose going moves the rest
least from their first share of the way), and each ring's way comes from its CURRENT share of the way along, so a
shorter dragon is the same smooth S drawn with fewer rings (round 3; it was a zig-zag of straight runs when rings
went from the middle of each bend); below 40 rings the S eases from a wave and a half to one round S that arches a
little higher. Then the limbs' outer reaches; more rings; at 31 it is a shorter dragon (head, antlers, whiskers,
mane, 14 rings in one S, four limbs of a reach and a claw, the tuft); then the limbs (reaches, then claws); rings;
the whiskers' tips, the antlers, the whiskers; the last rings; the tuft and the mane; the head is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
NB = 79                       # body rings, b1 by the mane to b79 by the tuft
HEAD, MANE, ANTLER, WHISKER, LIMB, CLAW, TUFT = 4.5, 3.2, 3.4, 1.6, 2.0, 2.6, 3.8
BEND_GAP = 0.6               # extra room at a sharp turn between two rings, a share of the ring's size times (1 - cos turn)
WAVE = 52.0                   # rings in one whole wave of the S (chosen): 79 rings make a wave and a half, three great humps
LEVEL_AT = 14                 # the ring where the S is level at a hump's crest: so the steepest points fall at rings 1, 27, 53, 79
RISE = 52.0                   # degrees the S swings either side of level (chosen): big, a child's S
WEAVE = 14.0                  # degrees it weaves side to side, a quarter wave out of step (chosen): it snakes from above too
LIMB_AT = (27, 53)            # the rings the limb pairs grow from: a third and two thirds of the way along
SHORT_RISE = 1.2             # the share of RISE a 14-ring dragon arches by (chosen)
ANTLER_WAY = (0.45, 0.85, -0.3)  # an antler's beam: up off the brow, a little out and back (round 3: was raked 0.55 back, a feeler)
WHISKER_WAY = ((0.5, 0.42, -0.76), (0.16, 0.2, -0.97))  # a whisker's two reaches: out and up off the snout, then streaming back above the body (round 3: was back and down, hidden behind the skull from the side)
LIMB_OFF = 18.5              # how far off its ring's axis a limb roots, in the ring's own units


def ring_scale(j):
    """A ring's scale by its place: thickest a fifth of the way along, then slimming to 0.6 at the tail (the bar on how far a survivor moves holds it there),
    so the S ends in a whip (art review 2026-12-19: was 0.78, a bottle-brush cut off square; the tuft finishes the whip)."""
    u = (j - 1) / (NB - 1)
    return K * (1.06 - 0.46 * (max(0.0, u - 0.2) / 0.8) ** 1.0 - 0.06 * max(0.0, 0.2 - u) / 0.2)


def ring_way(u, n=NB):
    """The way a ring trails (out of the head's +z travel), set by its CURRENT share u of the way along the body (0 by
    the mane, 1 by the tuft), so a shorter dragon is the same smooth S drawn with fewer rings, not the old S with its
    middles cut out. n is how many rings are left: below 40 the S eases to fewer waves and a lower rise, so no turn
    between two rings is sharper than at the top (a 14-ring dragon is one round S, not a zig-zag)."""
    waves = waves_at(n)
    rise = RISE * rise_share(n)
    x = waves * u - 0.25                                         # level at a hump's crest a quarter wave in, as at the top
    th = math.radians(rise * math.sin(2 * math.pi * x))
    ph = math.radians(WEAVE * math.cos(2 * math.pi * x))
    return (math.sin(ph), math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph))


def waves_at(n):
    """Waves of the S with n rings: 1.5 (three humps) down to 40 rings, easing to 1.0 (one S) at 14 and below (chosen)."""
    top = (NB - 1) / WAVE
    return top if n >= 40 else 1.0 + (top - 1.0) * max(0.0, (n - 14) / 26.0)


def rise_share(n):
    """The share of RISE kept with n rings (chosen): all of it down to 40, rising to 1.2 of it at 14 (a short dragon
    arches higher, so its one S still reads round), then easing to 0.2 with the last two (three rings cannot bend)."""
    if n >= 40:
        return 1.0
    if n >= 14:
        return SHORT_RISE + (1.0 - SHORT_RISE) * (n - 14) / 26.0
    return 0.2 + (SHORT_RISE - 0.2) * max(0.0, (n - 2) / 12.0)


def _even_order():
    """Every ring in the order it withers, so that whatever is left stays spread evenly along the body: each step takes
    the ring whose going moves the others least from their first share of the way along (the limb rings b27 and b53
    and the end rings b1 and b79 go last), so each ring keeps nearly its first share, and with it its way."""
    left, out = list(range(1, NB + 1)), []
    late = {1: 3, NB: 3, LIMB_AT[0]: 2, LIMB_AT[1]: 2}
    while len(left) > 1:
        best = None
        for j in left:
            rest = [k for k in left if k != j]
            m = len(rest) - 1
            dev = max(abs((r / m if m else 0.0) - (k - 1) / (NB - 1)) for r, k in enumerate(rest))
            key = (late.get(j, 0), round(dev, 9), -j)
            if best is None or key < best[0]:
                best = (key, j)
        left.remove(best[1])
        out.append(f"b{best[1]}")
    out.append(f"b{left[0]}")
    return out


def _order():
    rings = _even_order()
    o = []
    o += rings[:57]                                                       # 100 -> 43: the S shortens evenly
    o += [f"l{k}_2" for k in (0, 3, 1, 2)]                                # 43 -> 39: the limbs' outer reaches
    o += rings[57:65]                                                     # 39 -> 31: 14 rings left; a shorter dragon
    o += [f"l{k}_1" for k in (0, 3, 1, 2)]                                # 31 -> 27
    o += [f"l{k}_claw" for k in (0, 3, 1, 2)]                             # 27 -> 23
    o += rings[65:71]                                                     # 23 -> 17
    o += ["w0_2", "w1_2", "antler0", "antler1", "w0_1", "w1_1"]          # 17 -> 11
    o += rings[71:]                                                       # 11 -> 3: the last rings
    o += ["tuft", "mane"]                                                 # 3 -> 1: the head is the last
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99, (len(ORDER), len(set(ORDER)))

# How it moves (deliberately bonkers: no real animal; a dragon dance). In the dance a team carries the dragon on
# poles; the lead pole sets a rise and fall that each pole after it copies a beat later, so a wave runs from head to
# tail while the body itself stays in its S. The numbers are CHOSEN, not measured: 0.25 Hz (a slow kaiju beat); the
# wave is as long as the S's own (WAVE rings), so the S seems to roll back down the body; each ring rises and falls
# 0.04 of the body's length, straight up and down as the poles do, a beat later the further down the body it is
# (lag = distance along the body over the S's wavelength), and tilts to lie along the wave. The limbs paddle fore and aft in a
# diagonal gait (front left with rear right), 0.12 of a reach. The whiskers stream: a wave down them, 0.08 of their
# length at the tips. The tuft and the mane follow the ring beside them.
MOTION = {"kind": "wave", "frequency_hz": 0.25, "squeeze_share": 0.5,
          "body": {"chain": "spine", "amplitude_of_length": 0.04, "wavelength_rings": WAVE, "runs": "head to tail",
                   "formula": "every ring (and the skull, mane and tuft) rises and falls straight up by A sin(2 pi (f t - d / W)), A = 0.04 of the body's length, d its distance along the body from the skull, W = WAVE rings; it tilts about the colony's x by atan(2 pi A / W) cos(...) to lie along the wave"},
          "limbs": {"chains": "limb*", "amplitude_of_reach": 0.12, "gait": "diagonal: front left and rear right together", "formula": "each reach rides its ring's rise and fall and swings fore and aft in the same beat, more toward the claw; the other diagonal swings the other way"},
          "whiskers": {"chains": "whisker*", "amplitude_tip": 0.08, "formula": "a reach at share u is moved across by 0.08 * whisker length * u^1.5, one wave a whisker"},
          "source": "chosen numbers: the dragon dance (a lead pole's rise and fall copied a beat later down the poles); no animal, on purpose",
          # In the game it swims ALONG ITS OWN S (Garrett, 2026-12-13: a wingless eastern dragon travels "in a 3d
          # hierarchical sinusoidal pattern", the motion locked to the geometry so it "traces through its own path"):
          # the S is taken out of the station places and becomes the path the head swims, fixed in space, so every ring
          # passes where the head passed (shapeshifter/serpent.py). Over the S rides a SWELL, a slower 3D wave: its
          # wavelength a multiple of the S's (not a whole one, so no two laps trace the same line), its rise a share of
          # the S's rise, and an outward sway (never inward, toward the membrane). The numbers are CHOSEN. The dance's
          # rise and fall of the rings is the path's now; the limbs still paddle and the whiskers still stream.
          "path": {"kind": "serpent", "swell_wave_of_s": 2.7, "swell_rise_of_s": 1.0, "swell_out_of_s": 0.5}}

COLONY = {"name": "Dragon", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 4, "becomes": "kraken",
          "premise": "An eastern dragon that swims through open space as a dragon dance moves: a great S of ridged rings, antlers, whiskers, a mane, four clawed limbs and a flame of a tail.",
          "science": "None, on purpose (strikingly aphysical): it moves like the dance, a wave from head to tail copied pole by pole, 0.25 Hz (chosen).",
          "motion": MOTION}


def _frame(st):
    m = CO.quat_matrix(st["q"])
    return [m[i][0] for i in range(3)], [m[i][1] for i in range(3)], [m[i][2] for i in range(3)]


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    items = [("head", "dragon_head", "head", round(K * HEAD, 4))]
    ways = [(0.0, 0.0, -1.0)]
    if "mane" in have:
        items.append(("mane", "dragon_mane", "body", round(K * MANE, 4)))
    rings = [j for j in range(1, NB + 1) if f"b{j}" in have]
    if "mane" in have:
        ways.append((0.0, 0.0, -1.0))                                       # the mane trails level behind the skull
    for r, j in enumerate(rings):
        items.append((f"b{j}", "dragon_seg", "body", round(ring_scale(j), 4)))
        ways.append(ring_way(r / max(1, len(rings) - 1), len(rings)))
    if "tuft" in have:
        last = rings[-1] if rings else 1
        items.append(("tuft", "dragon_tuft", "tail", round(ring_scale(last) * TUFT, 4)))
        ways.append(ring_way(1.0 + 1.0 / max(1, len(rings) - 1), len(rings)))
    out = CO.chain(items, back=lambda i: ways[i], name="spine")
    shift = [0.0, 0.0, 0.0]                                    # room at a sharp turn (only where rings have gone from a bend)
    for i in range(1, len(out)):
        a, b = _norm(ways[i - 1]), _norm(ways[i])
        cos_t = sum(a[k] * b[k] for k in range(3))
        extra = BEND_GAP * (1.0 - cos_t) * 27.0 * out[i]["s"]
        mid = _norm([a[k] + b[k] for k in range(3)])
        shift = [shift[k] + mid[k] * extra for k in range(3)]
        out[i]["p"] = [round(out[i]["p"][k] + shift[k], 2) for k in range(3)]
    head = out[0]
    hs = head["s"]
    for k, sx in enumerate((1.0, -1.0)):                       # the antlers: off the brow, raked up, out and back
        if f"antler{k}" in have:
            out += CO.chain([(f"antler{k}", "dragon_antler", "horn", round(K * ANTLER, 4))], start=(sx * 6.0 * hs, 12.0 * hs, -6.0 * hs),
                            back=_norm((ANTLER_WAY[0] * sx, ANTLER_WAY[1], ANTLER_WAY[2])),
                            side=(0.0, 0.0, 1.0), name=f"antler{k}", first_at_start=False)
    for k, sx in enumerate((1.0, -1.0)):                       # the whiskers: from the snout's sides, streaming back and out
        n = sum(1 for i in (1, 2) if f"w{k}_{i}" in have)
        if n:
            wy = [_norm((sx * WHISKER_WAY[0][0], WHISKER_WAY[0][1], WHISKER_WAY[0][2])), _norm((sx * WHISKER_WAY[1][0], WHISKER_WAY[1][1], WHISKER_WAY[1][2]))]
            its = [(f"w{k}_{i}", "dragon_whisker", "whisker", round(K * WHISKER, 4)) for i in range(1, n + 1)]
            out += CO.chain(its, start=(sx * 13.0 * hs, -2.0 * hs, 22.0 * hs), back=lambda i, wy=wy: wy[i], side=(0.0, 1.0, 0.0),
                            name=f"whisker{k}", first_at_start=False)
    by_id = {st["id"]: st for st in out}
    for pair, j in enumerate(LIMB_AT):                         # the limbs: a pair off ring j, down, out and raked back
        ring = by_id.get(f"b{j}")
        if ring is None:
            continue
        x, y, f = _frame(ring)
        down = _norm(_vec_off((0.0, -1.0, 0.0), f))
        for side_i, sx in enumerate((1.0, -1.0)):
            k = 2 * pair + side_i
            n = sum(1 for i in (1, 2) if f"l{k}_{i}" in have)
            its = [(f"l{k}_{i}", "dragon_limb", "limb", round(K * LIMB, 4)) for i in range(1, n + 1)]
            if f"l{k}_claw" in have:
                its.append((f"l{k}_claw", "dragon_claw", "claw", round(K * CLAW, 4)))
            if not its:
                continue
            out_dir = list(_norm(_vec_off((sx, 0.0, 0.0), f)))
            r = LIMB_OFF * ring["s"] * (1.0 if n else 1.35)      # a bare claw (its reaches gone) roots further out, clear of the ring
            start = tuple(ring["p"][i] + (0.6 * out_dir[i] + 0.8 * down[i]) * r - f[i] * 8.0 * ring["s"] for i in range(3))
            rk = 1.0 if pair == 0 else -1.0                       # the front pair reaches forward, the rear pair back: a stride
            # an elbowed leg, so from above it bends like a lizard's and is not a strut: the upper reach hangs out, down and a
            # little toward the body's middle, the lower reach and the claw turn back out, fore (front pair) or aft (rear
            # pair); all in the colony's frame, whatever the ring's slope (round 3: was straight out, a strut from above)
            reach = [_norm((0.65 * sx, -0.72, -0.28 * rk)), _norm((0.4 * sx, -0.85, 0.38 * rk)), _norm((0.3 * sx, -0.8, 0.5 * rk))]
            out += CO.chain(its, start=start, back=lambda i, reach=reach, n=len(its): reach[i if i < n - 1 else (2 if n == 3 else n - 1)],
                            side=tuple(f), name=f"limb{k}", first_at_start=False)
    return out


def _vec_off(y, f):
    """y with its part along f removed: a way square to the ring's axis."""
    d = sum(y[i] * f[i] for i in range(3))
    return [y[i] - d * f[i] for i in range(3)]


TILT_SIGN = -1.0


def motion(c, sts):
    """Each station's share of the dance (colony.MOTION_FORMULA): every ring and the head rise and fall straight up and
    down (as the poles do), each a beat after the one ahead, tilting about the colony's x to lie along the wave; the
    limbs paddle fore and aft; the whiskers stream."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    spine = chains.get("spine", [])
    length = math.dist(spine[0]["p"], spine[-1]["p"]) if len(spine) > 1 else 1.0
    amp = MOTION["body"]["amplitude_of_length"] * length
    wl = WAVE * 25.0 * K                                        # the dance's wavelength in u: the S's own at the top count
    along = 0.0
    for i, st in enumerate(spine):                             # a beat later the further down the body (by distance, so a
        if i:                                                  # shorter dragon still dances as one piece)
            along += math.dist(spine[i - 1]["p"], st["p"])
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": along / wl, "tilt": TILT_SIGN * math.atan(amp * 2 * math.pi / wl), "hinge": (1.0, 0.0, 0.0)}
    head = out.get("head", {"a": (0.0, 0.0, 0.0), "lag": 0.0, "tilt": 0.0, "hinge": (1.0, 0.0, 0.0)})
    by_id = {st["id"]: st for st in sts}
    for name, ch in chains.items():
        if name.startswith("limb"):                            # a limb rides its ring's rise and fall, and paddles in the same beat
            k = int(name[4:])
            ring = by_id.get(f"b{LIMB_AT[k // 2]}")
            rm = out.get(ring["id"]) if ring else head
            fwd = _frame(ring)[2] if ring else (0.0, 0.0, 1.0)
            gait = 1.0 if k in (0, 3) else -1.0                # diagonal: front left with rear right
            for i, st in enumerate(ch):
                u = (i + 1) / len(ch)
                pad = gait * MOTION["limbs"]["amplitude_of_reach"] * 32.0 * st["s"] * u
                out[st["id"]] = {"a": tuple(rm["a"][c] + fwd[c] * pad for c in range(3)), "lag": rm["lag"]}
        elif name.startswith("antler"):                        # the antlers ride the skull
            out[ch[0]["id"]] = dict(head)
        elif name.startswith("whisker"):                       # the whiskers ride the skull and stream out and in
            wlen = sum(90.0 * st["s"] for st in ch)
            for i, st in enumerate(ch):
                u = (i + 1) / len(ch)
                x, y, f = _frame(st)
                w = MOTION["whiskers"]["amplitude_tip"] * wlen * u ** 1.5
                out[st["id"]] = {"a": tuple(head["a"][c] + x[c] * w for c in range(3)), "lag": head["lag"] + 0.04 * i,
                                 "tilt": math.atan(w / (90.0 * st["s"])), "hinge": tuple(y)}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Time", "Jade")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "dragon_head"}, "Mass", "Gold"),
    ({"part": "dragon_antler"}, "Mass", "Gold"),
    ({"part": "dragon_mane"}, "Space", "Gold"),
    ({"part": "dragon_whisker"}, "Space", "Gold"),
    ({"part": "dragon_tuft"}, "Space", "Gold"),
    ({"part": "dragon_claw"}, "Charge", "Gold"),     # gold claws on jade limbs
    ({"part": "dragon_limb"}, "Charge", "Jade"),
    ({"id": "b[0-9]*[05]"}, "Time", "Gold"),         # every fifth ring is a gold dorsal band down the S
    ({"part": "dragon_seg"}, "Time", "Jade"),        # the endless S: Time
]
