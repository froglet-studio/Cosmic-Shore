"""Luna moth (Giant: 20 to 30 crystals): a pale green moth as big as a cell: four vast fanned wings with a ringed
eyespot on each, two broad feathered antennae, and two hindwing tails that twist away behind, longer than the body.

THE REAL ANIMAL: Actias luna, a North American silk moth (Saturniidae): wingspan about 8 to 11.5 cm, pale lime
wings each with one eyespot, the forewing's leading edge (the costa) dark maroon; the hindwings run out into long
twisted tails; the males' antennae are broad and feathered (bipectinate); the adults do not feed (from memory, not
looked up). A child draws: four big wings with spots, two long tails trailing behind, two feathery antennae.
THE HYPERSEA'S: one member a crystal, 30 at its top. Each wing is a FAN of broad rays from one root point inside the
thorax, each ray a chain of sector panels (parts/luna_moth_panel.py: the piece of a 44-degree sector from D to D + L
out from the root, so the next panel of a ray is three times its scale and neighbouring rays meet edge to edge
whatever their lengths): the forewing two rays, the leading one longer (the pointed apex), the hindwing one ray a
little below it; each fan is raised 15 degrees outward (a shallow V from ahead). An eyespot panel
(parts/luna_moth_eyespot.py) is the outer panel of the forewing's leading ray and of the hindwing; the body is a head,
a thorax and four abdomen segments of one furred barrel part; each antenna is two feather reaches; each tail is four
reaches of twisted ribbon from the hindwing's trailing corner, each a quarter turn on from the last.
DELIBERATELY BONKERS (exaggerated, Garrett 2026-12-13 item 20): the tails are about three body lengths long (a real
luna's are about one), the antennae longer than the head and thorax together, the eyespots fill their panel; and its
size (a cell and a third long, two thirds of a cell across).

WHAT WITHERS: the forewing's trailing outer panel, the tail tips, the abdomen's end, the antennae's outer reaches, the
next abdomen segment, the tails' third reaches (20: a full moth, tails two reaches long); then the forewing's trailing
ray, the abdomen, the tails to one reach, the antennae, the head (11: the thorax, four wings with their eyespots, a
tail each: the wings and tails are the silhouette's nouns, so they stay longest); then the tails, the hindwings, the
forewings; the thorax is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 4.0                              # a Giant's member scale (chosen, as the Lion's mane)
BODY = [("head", 0.75), ("thorax", 1.35), ("abd1", 1.25), ("abd2", 1.1), ("abd3", 0.9), ("abd4", 0.7)]   # segments, scales over S
PANEL = CO.load_part("luna_moth_panel")
D_P, L_P = 30.0, PANEL["rear"]       # a panel's sector: from D to D + L out from its fan's root (parts/luna_moth_panel.py)
GROW = (D_P + L_P) / D_P             # the next panel of a ray is this many times the scale of the one before (3)
HALF = math.degrees(math.atan(0.4))  # a ray's half-angle (the panel's T = 0.4): rays 2 HALF apart meet edge to edge
SPREAD = 2 * HALF
# The forewing: two broad rays, angles from straight out (+ forward); the leading one longer: the pointed apex.
FORE_AT, FORE_Y = (0.5, 0.25), 0.0   # the fan's root: this share of the thorax's radius out, this share of its length back
FORE_RAYS = [(12.0, 4.4), (12.0 - SPREAD, 3.5)]      # (angle, inner panel's scale), leading first
# The hindwing: one broad ray out and back, a little below the forewing (it tucks under it, as a real moth's does).
HIND_AT, HIND_Y = (0.45, 0.85), -14.0
HIND_RAY = (-64.0, 3.7)
TAIL_S, TAIL_TAPER = 7.6, 0.85       # the tail's first reach's scale; each reach after it is TAIL_TAPER of the one before
TAIL_WAY = [-84.0, -92.0, -99.0, -105.0]   # degrees from straight out: back, then curling a little in (chosen)
DIHEDRAL = 15.0                      # degrees each wing's plane is raised outward: a shallow V from ahead (chosen)
ANT_WAY = ((0.55, 0.42, 0.72), (0.48, 0.4, 0.78))   # an antenna's two reaches: forward, out and a little up (chosen)
ANT_S = (1.25, 0.94)                 # the two reaches' scales over S: the outer one starts where the inner narrows


def _body():
    items = [(k, "luna_moth_body", "head" if k == "head" else "body", round(S * f, 4)) for k, f in BODY]
    return CO.chain(items, name="body")


def _lift(v, sign):
    """A vector in a flat wing's plane, turned about the travel axis so the wing rises outward by DIHEDRAL."""
    c, s = math.cos(math.radians(DIHEDRAL)), sign * math.sin(math.radians(DIHEDRAL))
    return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]]


def _ray(sign, root, ang, s0, members, name):
    """One ray of a fan: panels end to end out from `root` (the fan's root point) at `ang` degrees from straight out,
    each GROW times the one before; `members` = [(id, part)] inner first. The fan's plane is raised by DIHEDRAL."""
    a = math.radians(ang)
    d = _lift([sign * math.cos(a), 0.0, math.sin(a)], sign)
    side = _lift([-math.sin(a), 0.0, sign * math.cos(a)], sign)   # in the wing's plane, square to the ray
    out, s, r = [], s0, D_P * s0
    for i, (mid, part) in enumerate(members):
        out.append({"id": mid, "part": part, "role": "limb", "p": [round(root[0] + d[0] * r, 2), round(root[1] + d[1] * r, 2), round(root[2] + d[2] * r, 2)],
                    "q": CO.quat_facing([-c for c in d], side), "s": round(s, 4), "chain": name, "u": round(i / max(1, len(members) - 1), 4)})
        r += L_P * s
        s *= GROW
    return out


def _full():
    body = _body()
    th = next(st for st in body if st["id"] == "thorax")
    th_r, th_len = 12.0 * th["s"], 24.0 * th["s"]
    head = body[0]
    out = list(body)
    for sign, sd in ((1, "r"), (-1, "l")):
        # the antennae: two reaches each, from the head's root, forward and out past the head
        hp = CO.tail_point(head)
        at = [sign * 0.9 * 12.0 * head["s"], 0.3 * 12.0 * head["s"], hp[2] + 0.35 * 24.0 * head["s"]]
        for i, (way, f) in enumerate(zip(ANT_WAY, ANT_S)):
            w = [sign * way[0], way[1], way[2]]
            side = CO._unit([w[2], 0.0, -w[0]])
            st = CO.chain([(f"a{i + 1}{sd}", "luna_moth_antenna", "limb", round(S * f, 4))], start=at, back=w, side=side,
                          name=f"ant{sd}", first_at_start=False)[0]
            st["u"] = float(i)
            out.append(st)
            at = CO.tail_point(st)
        # the forewing: the leading ray's outer panel carries the eyespot
        fr = [sign * FORE_AT[0] * th_r, FORE_Y, th["p"][2] - FORE_AT[1] * th_len]
        for j, (ang, s0) in enumerate(FORE_RAYS):
            outer = "luna_moth_eyespot" if j == 0 else "luna_moth_panel"
            out += _ray(sign, fr, ang, s0, [(f"f{j}i{sd}", "luna_moth_panel"), (f"f{j}o{sd}", outer)], f"fore{sd}{j}")
        # the hindwing
        hr = [sign * HIND_AT[0] * th_r, HIND_Y, th["p"][2] - HIND_AT[1] * th_len]
        out += _ray(sign, hr, HIND_RAY[0], HIND_RAY[1], [(f"hi{sd}", "luna_moth_panel"), (f"ho{sd}", "luna_moth_eyespot")], f"hind{sd}")
        # the tail: from the hindwing's trailing corner, four twisted reaches
        reach = (D_P + L_P + L_P * GROW) * HIND_RAY[1]
        a = math.radians(HIND_RAY[0] - 0.75 * HALF)
        corner = _lift([sign * math.cos(a) * reach * 0.96, 0.0, math.sin(a) * reach * 0.96], sign)
        at = [hr[c] + corner[c] for c in range(3)]
        for i, ang in enumerate(TAIL_WAY):
            b = math.radians(ang)
            d = [sign * math.cos(b), 0.0, math.sin(b)]
            side = [-d[2], 0.0, d[0]] if i % 2 == 0 else [0.0, 1.0, 0.0]   # each reach a quarter turn on from the one before
            st = CO.chain([(f"t{i + 1}{sd}", "luna_moth_tail", "tail", round(TAIL_S * TAIL_TAPER ** i, 4))], start=at, back=d, side=side,
                          name=f"tail{sd}", first_at_start=False)[0]
            st["u"] = round(i / (len(TAIL_WAY) - 1), 4)
            out.append(st)
            at = CO.tail_point(st)
    return out


FULL = _full()
BY_ID = {st["id"]: st for st in FULL}


def _pair(k):
    return [k + "r", k + "l"]


ORDER = (_pair("f1o") + _pair("t4") + ["abd4"] + _pair("a2") + ["abd3"] + _pair("t3")               # 30 -> 20
         + _pair("f1i") + ["abd2"] + _pair("t2") + _pair("a1") + ["head", "abd1"]                    # 20 -> 11
         + _pair("t1") + _pair("ho") + _pair("hi") + _pair("f0o") + _pair("f0i"))                    # 11 -> 1: the thorax last
assert len(ORDER) == 29 and len(set(ORDER)) == 29 and set(ORDER) == set(BY_ID) - {"thorax"}, sorted(set(BY_ID) ^ set(ORDER))

# How it moves (science). A moth flies by flapping: each wing beats about its root, and the tip travels furthest.
# The luna moth's long hindwing tails twirl as it flies, and the spinning tails draw a bat's sonar-guided attack away
# from the body: Barber, Leavell, Keener, Breinholt, Chadwell, McClure, Hill and Kawahara 2015, PNAS 112:2812
# ("Moth tails divert bat attack: evolution of acoustic deflection"): bats aimed at the tails in about half their
# attacks on tailed moths, and moths whose tails were cut off were caught far more often (the 47 % and the escape
# figures from memory, not looked up). A saturniid beats its wings slowly for a moth, a few to about ten times a
# second (from memory, not looked up); a moth the size of a cell beats at 0.4 Hz (chosen).
# The formula gives one station ONE sine wave with its tilt a quarter cycle from its heave, so a rigid flap about the
# root (tilt in step with heave) cannot be drawn: each panel turns by 0.35 rad (chosen) about its own crystal, and
# the outer panel's crystal rides the inner one's tail point, so the beat runs OUT along each wing as a wave (the
# outer panel a little over a quarter cycle behind the inner). Joints are solved one by one
# (an outer panel's crystal rides its inner panel's tail point). Each tail reach rides the hindwing's corner and ROLLS
# about its own axis, more toward the tip; all in step, since one station has one lag and a roll a quarter cycle
# later per reach would part the reaches' heave: the twirl grows down the tail rather than running down it.
MOTION = {"kind": "flap", "frequency_hz": 0.4, "squeeze_share": 0.5,
          "wings": {"chains": "fore*, hind*", "flap_rad": 0.35, "span_lag": 0.25,
                    "formula": "every panel turns by flap_rad cos(2 pi x) about the line square to its ray in the wing's plane; an inner "
                               "panel's crystal (near the root) does not heave, its lag span_lag u (u its share of the semispan); an outer "
                               "panel's crystal heaves and lags so it rides the inner panel's tail point (solved): a beat that runs out to the tip"},
          "tails": {"chains": "tail*", "roll_rad": [0.5, 0.8, 1.1, 1.4],
                    "formula": "every reach heaves with the hindwing's corner (amplitude and lag solved from its panel's heave and tilt) and rolls "
                               "about its own axis by roll_rad[reach] cos(2 pi x), all in step: the twirl grows toward the tip"},
          "source": "Barber et al. 2015, PNAS 112:2812 (spinning tails divert bat attacks); the wingbeat from memory, not looked up; amplitudes and lags chosen"}

COLONY = {"name": "Luna moth", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "lionsmane",
          "premise": "A pale green moth as big as a cell: four vast fanned wings with ringed eyespots, feathered antennae, and two twisted tails "
                     "longer than its body that spin as it flies.",
          "science": "The luna moth's spinning hindwing tails divert bat sonar attacks away from the body (Barber et al. 2015, PNAS 112:2812).",
          "motion": MOTION}

SEMISPAN = max(math.hypot(st["p"][0], st["p"][1]) + L_P * st["s"] for st in FULL if st["chain"].startswith(("fore", "hind")))


def layout(c):
    have = set(ORDER[29 - (c - 1):]) if c > 1 else set()
    have.add("thorax")
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in FULL if st["id"] in have]


def _axis(st):
    m = CO.quat_matrix(st["q"])
    return [m[0][2], m[1][2], m[2][2]]                 # the member's own +z (it runs out along -z)


def _ride(a, lag, tilt, hinge, r):
    """The heave (amplitude, lag) a point r from a moving station's crystal makes: its crystal heaves a sin(2 pi x)
    and its turn tilt cos(2 pi x) about hinge moves r by tilt (hinge x r); the sum is one sine of its own phase."""
    k = tilt * CO._cross(hinge, r)[1]
    return math.hypot(a, k), lag - math.atan2(k, a) / (2 * math.pi)


def _solve():
    """Every station's motion at the top count, solved JOINT BY JOINT: a ray's inner panel takes the span wave at its
    place; the outer panel's crystal rides the inner one's tail point (amplitude and lag solved), then tilts by the
    wave's slope; each tail reach rides the hindwing's corner and rolls about its own axis, all in step (so its rear,
    on that axis, stays on the next reach's crystal)."""
    out = {}
    w = MOTION["wings"]
    for st in FULL:
        if not st["chain"].startswith(("fore", "hind")) or st["u"] > 0:
            continue
        ray = [x for x in FULL if x["chain"] == st["chain"]]
        prev = None
        for x in ray:
            out_dir = [-v for v in _axis(x)]
            hinge = CO._unit(CO._cross(out_dir, (0.0, 1.0, 0.0)))
            if prev is None:                           # the inner panel's crystal sits near the root: it barely heaves
                amp, lag = 0.0, w["span_lag"] * math.hypot(x["p"][0], x["p"][1]) / SEMISPAN
            else:
                pm = out[prev["id"]]
                amp, lag = _ride(pm["a"][1], pm["lag"], pm["tilt"], pm["hinge"], [CO.tail_point(prev)[c] - prev["p"][c] for c in range(3)])
            out[x["id"]] = {"a": (0.0, amp, 0.0), "lag": lag, "tilt": -w["flap_rad"], "hinge": hinge}
            prev = x
    for sd in "rl":
        ho, t1 = BY_ID[f"ho{sd}"], BY_ID[f"t1{sd}"]
        pm = out[ho["id"]]
        amp, lag = _ride(pm["a"][1], pm["lag"], pm["tilt"], pm["hinge"], [t1["p"][c] - ho["p"][c] for c in range(3)])
        for i, roll in enumerate(MOTION["tails"]["roll_rad"]):
            st = BY_ID[f"t{i + 1}{sd}"]
            out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": lag, "tilt": roll, "hinge": _axis(st)}
    return out


def motion(c, sts):
    return {st["id"]: MOVES[st["id"]] for st in sts if st["id"] in MOVES}


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
EXPRESSES = ("Space", "Jade")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "luna_moth_body"}, "Mass", "Blue"),             # the stout furred body: Mass, blue-white
    ({"part": "luna_moth_antenna"}, "Charge", "Gold"),        # the feathered antennae: gold combs
    ({"id": "f0o[rl]"}, "Space", "Gold"),                     # the forewing eyespots: gold rings
    ({"part": "luna_moth_eyespot"}, "Space", "Ruby"),         # the hindwing eyespots: ruby rings
    ({"id": "t[12][rl]"}, "Space", "Jade"),                   # the tail's root: still wing
    ({"id": "t3[rl]"}, "Time", "Blue"),                       # the tail's twist: Time (it spins)
    ({"id": "t4[rl]"}, "Time", "Ruby"),                       # the tail's tip: maroon
    ({"part": "luna_moth_panel"}, "Space", "Jade"),           # the vast pale green wings
]


MOVES = _solve()
