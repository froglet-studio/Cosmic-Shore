"""Ruby Hydra (Kaiju: 50 to 100 crystals): a many-headed sea serpent: one massive finned trunk, five long necks that
fan forward out of its shoulder, each ending in a horned head with its jaws agape on hooked fangs, and a long whip of
a tail that ends in a spade and the sting.

THE REAL ANIMAL: none, on purpose. The studio's rule is that each thing is true science or strikingly aphysical,
never "almost real"; this one is BONKERS: the hydra of story (one body, many heads) crossed with the sea serpent of
the old charts (spined fins, a tail as long as the body). A child draws: a fat body, a fan of long necks each with a
toothy head, a long tail.
THE HYPERSEA'S: one member a crystal, 100 at its top: the trunk (chest, two bellies, hips), five necks (14 reaches in
the middle one, 12 in the two beside it, 10 in the outer two), five heads, a tail of 25 reaches and the spade, two
pectoral fins, two pelvic fins and three dorsal sails. The whole icon lies in ONE plane (the side view): the five
necks fan in it like the fingers of a hand, the jaws gape in it, the sails stand in it and the tail's slow S and
spade lie in it; only the paired fins and the heads' horns reach out of it. One signature, exaggerated: the fan of
heads, and the middle one leads (the longest neck, the largest head); the trunk and the tail step down.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: the fan of necks and heads (sea_hydra_neck, sea_hydra_head); the fat
body with fins (sea_hydra_chest, sea_hydra_body, sea_hydra_hips, sea_hydra_fin); the long tail with a spade
(sea_hydra_tail, sea_hydra_fluke).

WHAT WITHERS (ORDER, reversed: the c-th id joins at c crystals): from 100 the necks shorten from their heads' ends (a
reach goes from just behind a head, so every head stays) and the tail from its spade's end (the spade and its sting
stay), round and round with the last two sails; then the first sail, the pelvic fins and the two bellies (36 -> 32).
At 31 it is chest and hips (one egg), five heads on necks of 5, 4, 4, 3 and 3 reaches, the two pectoral fins and a
tail of two reaches and the spade: still the five-headed serpent, handed at 30 to the Abyss Plesiosaur (a long-necked
flipper reptile, the nearest Giant). Below that the necks shorten again, the outer heads go, then the pectoral fins,
the inner heads, the tail; the middle head is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
TRUNK = 4.3                      # the trunk's scale over K
NECK_N = {0: 14, 1: 12, 2: 12, 3: 10, 4: 10}       # reaches a neck holds at the top count, by neck (0 the middle)
NECK0, NECK_END = 2.2, 1.15     # a neck reach's scale over K at the base and at reach 14 (by place: the same in every neck)
HEAD, HEAD_LEAD = 3.8, 4.5      # a head's scale over K; the middle head's
TAIL_N = 25
TAIL0, TAIL_TAPER = 3.9, 0.925    # the first tail reach's scale over K; each reach after is this share of the one before
FLUKE = 2.2                     # the spade's scale over K
FIN, PELVIC, SAIL = 2.9, 2.3, (2.1, 1.85, 1.6)
# each neck: (root's place on the shoulder, y and z in the chest's own units; fan angle in degrees, + toward +y)
NECKS = {0: (2.0, 2.0, 22.0), 1: (15.0, -1.0, 47.0), 2: (-11.0, -1.0, -3.0), 3: (28.0, -5.0, 72.0), 4: (-23.0, -5.0, -29.0)}
FLARE = 0.3                      # each neck turns out by this share of its fan angle more by its head (chosen)
WEAVE = (17.0, 1.0)               # degrees and waves of each neck's own S along its length (chosen)
TAIL_S = (14.0, 1.1, 0.15)       # the tail's slow S in the icon plane: degrees, waves along the tail, phase (chosen)


def neck_scale(i):
    return K * NECK0 * (NECK_END / NECK0) ** ((i - 1) / 13.0)


def tail_scale(i):
    return K * TAIL0 * TAIL_TAPER ** (i - 1)


def _order():
    """The c-th id joins at c crystals (the reverse is the wither order)."""
    o = ["h0", "chest", "n0_1", "n0_2", "hips", "t1", "fluke", "n1_1", "n2_1", "n1_2", "n2_2", "h1", "h2", "n0_3",
         "finR", "finL", "n3_1", "n4_1", "n3_2", "n4_2", "h3", "h4", "t2", "n0_4", "n1_3", "n2_3", "n3_3", "n4_3",
         "n0_5", "n1_4"]                                                    # 30: the shape handed down to a Giant
    o += ["n2_4"]                                                           # 31: five heads on necks of 5, 4, 4, 3, 3
    o += ["body1", "body2", "pelR", "pelL", "sail1"]                        # 32 -> 36: the trunk fills out
    queues = {"n0": [f"n0_{i}" for i in range(6, 15)], "n1": [f"n1_{i}" for i in range(5, 13)],
              "n2": [f"n2_{i}" for i in range(5, 13)], "n3": [f"n3_{i}" for i in range(4, 11)],
              "n4": [f"n4_{i}" for i in range(4, 11)], "t": [f"t{i}" for i in range(3, TAIL_N + 1)],
              "sail": ["sail2", "sail3"]}
    taken = {k: 0 for k in queues}
    while any(taken[k] < len(v) for k, v in queues.items()):
        k = min((k for k in queues if taken[k] < len(queues[k])), key=lambda k: ((taken[k] + 1) / len(queues[k]), list(queues).index(k)))
        o.append(queues[k][taken[k]])
        taken[k] += 1
    return o


ORDER = _order()
assert len(ORDER) == 100 and len(set(ORDER)) == 100, (len(ORDER), len(set(ORDER)))

# How it moves (deliberately bonkers: no real animal). The trunk swims by its tail: a slow wave runs down the tail in
# the icon plane, heave growing toward the spade (an eel's or a sea snake's anguilliform wave; the shape of the wave is
# science, the numbers are CHOSEN for a kaiju: 0.2 Hz, one wave over the tail, 0.06 of the tail's length at the spade).
# The five necks swing about their roots each on its own beat (lag by neck), stiff columns carried round as one, so the
# heads strike in turn, never together (one sine a station: a neck cannot also ripple without its reaches parting, so
# it does not). The fins and sails sweep with the trunk's beat as rigid turns.
MOTION = {"kind": "wave", "frequency_hz": 0.2, "squeeze_share": 0.5,
          "tail": {"amplitude_of_tail": 0.06, "waves_on_tail": 1.0, "formula": "a tail reach at share u of the tail heaves A u^1.5 sin(2 pi (f t - u)) in the icon plane, A = 0.06 of the tail's length, tilted to lie along the wave"},
          "necks": {"swing_rad": 0.06, "lag_by_neck": 0.2, "formula": "each neck swings about its root in the icon plane as one stiff column, 0.06 rad (chosen), each neck 0.2 cycle after the last, so the five heads strike in turn"},
          "source": "chosen numbers on an anguilliform wave (a sea snake's tail); the many heads are story, not science"}

COLONY = {"name": "Ruby Hydra", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "plesiosaur",
          "premise": "A many-headed sea serpent: a massive finned trunk, five long necks fanned forward like fingers, each with a horned head agape on hooked fangs, and a long tail ending in a spade.",
          "science": "None, on purpose (strikingly aphysical): the hydra of story; it swims by a slow anguilliform wave down its tail, 0.2 Hz (chosen), its necks swinging each on its own beat.",
          "motion": MOTION}


def _way(deg_y, deg_x=0.0):
    """A unit way in the icon plane (y, z), deg_y up from +z (forward); deg_x out of the plane toward +x."""
    a, b = math.radians(deg_y), math.radians(deg_x)
    return (math.sin(b), math.sin(a) * math.cos(b), math.cos(a) * math.cos(b))


def _neck_heading(j, place):
    """Neck j's direction at its reach of share `place` (0 at the shoulder, 1 at reach 14), by place."""
    fan = NECKS[j][2]
    amp, waves = WEAVE
    ph = 0.06 * j
    return fan * (1.0 + FLARE * place) + amp * math.sin(2 * math.pi * (waves * place + ph))


def _xf(st, local):
    m = CO.quat_matrix(st["q"])
    return [st["p"][i] + st["s"] * sum(m[i][j] * local[j] for j in range(3)) for i in range(3)]


def layout(c):
    have = set(ORDER[:c])
    st_trunk = K * TRUNK
    # the trunk and tail, backward from the chest (the chest's crystal is the colony's origin), in a slow S
    items, ways = [], []
    for k, part in (("chest", "sea_hydra_chest"), ("body1", "sea_hydra_body"), ("body2", "sea_hydra_body"), ("hips", "sea_hydra_hips")):
        if k in have:
            items.append((k, part, "body", round(st_trunk, 4)))
            ways.append((0.0, 0.0, -1.0))
    for i in range(1, TAIL_N + 1):
        if f"t{i}" in have:
            u = (i - 1) / (TAIL_N - 1)
            amp, waves, ph = TAIL_S
            items.append((f"t{i}", "sea_hydra_tail", "tail", round(tail_scale(i), 4)))
            a = amp * math.sin(2 * math.pi * (waves * u + ph))
            ways.append(tuple(-v for v in _way(a)))
    if "fluke" in have:
        items.append(("fluke", "sea_hydra_fluke", "tail", round(K * FLUKE, 4)))
        ways.append(ways[-1] if len(ways) > 4 else (0.0, 0.0, -1.0))
    out = CO.chain(items, back=lambda i: ways[i], name="spine") if items else []
    if "chest" not in have and out:                 # the trunk hangs from the chest's place even when the chest has gone
        dz = (CO.load_part("sea_hydra_chest")["rear"] * st_trunk + (CO.load_part(out[0]["part"])["front"] - CO.load_part(out[0]["part"])["nest"]) * out[0]["s"])
        for st in out:
            st["p"][2] = round(st["p"][2] - dz, 2)
    by_id = {st["id"]: st for st in out}
    # the necks and heads, forward from the shoulder, each reach facing its own way by its place
    neck_part, head_part = CO.load_part("sea_hydra_neck"), CO.load_part("sea_hydra_head")
    for j in range(5):
        ry, rz, _ = NECKS[j]
        at = [0.0, ry * st_trunk, rz * st_trunk]
        reaches = [i for i in range(1, NECK_N[j] + 1) if f"n{j}_{i}" in have]
        chain_items = [(f"n{j}_{i}", "sea_hydra_neck", "body", neck_scale(i), _way(_neck_heading(j, (i - 1) / 13.0))) for i in reaches]
        if f"h{j}" in have:
            last = (max(reaches) if reaches else 0) / 13.0
            chain_items.append((f"h{j}", "sea_hydra_head", "head", K * (HEAD_LEAD if j == 0 else HEAD), _way(_neck_heading(j, last))))
        behind = None
        for mid, part, role, s, d in chain_items:
            p = neck_part if part == "sea_hydra_neck" else head_part
            if behind is None:
                at = [at[k] + d[k] * p["rear"] * s for k in range(3)]
            else:
                bs, bd = behind
                at = [at[k] + bd[k] * (neck_part["front"] - neck_part["nest"]) * bs + d[k] * p["rear"] * s for k in range(3)]
            out.append({"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in at], "q": CO.quat_facing(list(d), (1.0, 0.0, 0.0)),
                        "s": round(s, 4), "chain": f"neck{j}", "u": 0.0})
            behind = (s, d)
    # the fins: pectoral on the chest's flanks, pelvic on the hips', out of the icon plane, swept back; the sails upright
    fins = [("finR", "chest", 1.0, (27.0, 0.0, -14.0), 24.0, FIN), ("finL", "chest", -1.0, (-27.0, 0.0, -14.0), 24.0, FIN),
            ("pelR", "hips", 1.0, (26.0, 0.0, -10.0), 40.0, PELVIC), ("pelL", "hips", -1.0, (-26.0, 0.0, -10.0), 40.0, PELVIC)]
    for fid, host, sx, local, sweep, sc in fins:
        h = by_id.get(host)
        if fid not in have or h is None:
            continue
        start = _xf(h, local)
        a = math.radians(sweep)
        d = (sx * math.cos(a), 0.0, -math.sin(a))
        out += CO.chain([(fid, "sea_hydra_fin", "limb", round(K * sc, 4))], start=start, back=d, side=(0.0, 0.0, 1.0), name=fid)
    for n, (fid, host) in enumerate((("sail1", "body1"), ("sail2", "body2"), ("sail3", "hips"))):
        h = by_id.get(host)
        if fid not in have or h is None:
            continue
        start = _xf(h, (0.0, 38.5, -6.0))
        d = _way(90.0 - 32.0)
        d = (0.0, d[1], -d[2])
        out += CO.chain([(fid, "sea_hydra_fin", "fin", round(K * SAIL[n], 4))], start=start, back=d, side=(0.0, 0.0, 1.0), name=fid)
    for i, st in enumerate(out):
        st["u"] = round(i / max(1, len(out) - 1), 4)
    return out


def motion(c, sts):
    """Each station's share of the swim (colony.MOTION_FORMULA): the tail's wave in the icon plane, growing to the
    spade; each neck's weave, its own beat; the trunk, fins and sails ride a small bob."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    spine = chains.get("spine", [])
    tail = [st for st in spine if st["role"] == "tail"]
    tl = sum(CO.load_part(st["part"])["rear"] * st["s"] for st in tail) or 1.0
    A = MOTION["tail"]["amplitude_of_tail"] * tl
    along = 0.0
    for st in spine:
        if st["role"] != "tail":
            out[st["id"]] = {"a": (0.0, 0.004 * tl, 0.0), "lag": 0.0}
            continue
        seg = CO.load_part(st["part"])["rear"] * st["s"]
        u = along / tl
        amp = A * max(u, 0.04) ** 1.5
        wl = tl / MOTION["tail"]["waves_on_tail"]
        out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": u, "tilt": -math.atan(2 * math.pi * amp / wl), "hinge": (1.0, 0.0, 0.0)}
        along += seg
    for j in range(5):                              # each neck swings about its root as one stiff column, its own beat
        ch = chains.get(f"neck{j}", [])
        if not ch:
            continue
        ry, rz, _ = NECKS[j]
        root = (0.0, ry * K * TRUNK, rz * K * TRUNK)
        th = MOTION["necks"]["swing_rad"]
        for st in ch:
            m = CO.quat_matrix(st["q"])
            across, hinge = (m[0][1], m[1][1], m[2][1]), (m[0][0], m[1][0], m[2][0])
            d = math.dist(root, st["p"])
            lag = MOTION["necks"]["lag_by_neck"] * j
            # a turn th about the member's x through its crystal, and its crystal carried round the root by the same turn:
            # tilt in step with heave (tilt_lag = lag + 0.25), so neighbouring reaches stay joined
            out[st["id"]] = {"a": tuple(-th * d * across[k] for k in range(3)), "lag": lag, "tilt": th, "tilt_lag": lag + 0.25, "hinge": hinge}
    for name in ("finR", "finL", "pelR", "pelL", "sail1", "sail2", "sail3"):
        for st in chains.get(name, []):
            m = CO.quat_matrix(st["q"])
            out[st["id"]] = {"a": (0.0, 0.004 * tl, 0.0), "lag": 0.0, "tilt": 0.18, "tilt_lag": 0.25 if name.startswith("pel") else 0.0,
                             "hinge": (m[0][0], m[1][0], m[2][0])}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Charge", "Ruby")    # its largest element share and its largest domain share
RECIPE = [
    ({"part": "sea_hydra_head"}, "Charge", "Gold"),      # five biting heads: the strike
    ({"part": "sea_hydra_fluke"}, "Charge", "Ruby"),     # the sting
    ({"part": "sea_hydra_fin"}, "Space", "Blue"),        # the spread fins and sails
    ({"part": "sea_hydra_tail"}, "Time", "Ruby"),        # the long whip: Time, the quick wave
    ({"id": r"n0_.*"}, "Mass", "Ruby"),                  # the middle neck, the heaviest column
    ({"part": "sea_hydra_neck"}, "Charge", "Ruby"),      # the necks that strike
    ({"chain": "spine"}, "Mass", "Jade"),                # the massive trunk
]
