"""Veil Octopus (Giant: 20 to 30 crystals): a great finless mantle bulb, a crown with two ringed eyes, and eight long
arms joined at their roots by a web, so the animal opens and claps shut like an umbrella as it jets.

THE REAL ANIMAL: an octopus (Octopoda) has no fins in the shallow-water octopods, no shell and no pen: a rounded
muscular mantle sac, eyes in raised sockets, and eight arms of equal build joined at their bases by the
interbrachial web. It swims mantle first by jets from the funnel, the arms trailing together; deep-sea octopods
with a deep web also swim by opening and closing the web like a medusa (from memory, not looked up: Wells 1978,
Octopus; Villanueva, Segonzac and Guerra 1997, Mar. Biol. 129:113). A child draws: a big round bag, two eyes, eight
curly arms.
THE HYPERSEA'S: one member a crystal, 30 at its top: the mantle as two members (the dome ahead, its staves lying on
the sac's surface between the sac's own, and the sac, which is the whole bulb's wall, so it is still a closed bulb
when the dome withers), the crown with the two eyes, the web, the beak at the hub of the arms (the only sting), the
funnel, and eight arms of three reaches (a root that carries the web on as two flaps, then two tapering reaches,
each one full wave, so the arms ripple). EXAGGERATED: the bulb (the widest thing on the body), the rippling arms,
and the veil: the web's umbrella and the flaps make one skin from arm to arm. Each arm's wave plane is rolled 30
degrees about the arm, so the ripples show from the side and from ahead. What it is NOT: the Kraken (a squid: a long
torpedo mantle with fins, ten limbs, two clubbed tentacles); this has no fins, no clubs and a short round bulb.

WHAT WITHERS: the funnel first; then the arms shorten from their tips, round and round, opposite arms first (29 ->
13); then the beak and the dome. So it is a veil octopus at 30, at 20 (a bulb, eyes, the web and eight two-reach
arms) and at 11 (the sac, the crown, the web and eight webbed arm roots: an umbrella with a round head). Then the
arm roots, the web and the sac; the crown is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S_MANTLE = 7.6             # the mantle's scale (chosen): the bulb about 440 u across, the widest thing on the body
S_CROWN = 7.0
S_WEB = 6.0
S_BEAK = 4.0
S_SIPHON = 4.0
ARM_ROOT, ARM_TAPER = 5.4, 0.95      # each reach of an arm is 0.95 of the one before (chosen)
REACHES = 3
ARM_AT = [22.5 + 45.0 * k for k in range(8)]      # on the web's eight staves (parts/octopus_web.py): none lies in the side or the top view's line of sight
ARM_TILT = 24.0           # degrees out from straight back: the web's flare runs on down every arm (chosen)
ARM_SPIN = 0.0             # degrees an arm's plane is turned from its root's ray (chosen)
WAVE_TWIST = 30.0          # degrees each arm's wave plane is rolled about the arm, so the waves show from ahead as well as from the side (chosen)
RIM = (46.0, -21.0)        # OctopusWeb.RIM: where an arm's root joins the web, at the web's scale 1
WAVE_L, WAVE_PLANE = 84.0, -4.5      # OctopusReach.WAVE_L and WAVE_PLANE (parts/octopus_reach.py)
SIPHON_AT = (16.0, -20.0, 30.0)      # the funnel, under the crown (-y, away from the eyes): out from the axis, along it (crown scale 1), turned out by degrees
ROUND = [0, 4, 2, 6, 1, 5, 3, 7]


def _order():
    """Every member but the crown, in the order it withers (first to go first). Its reverse is the order they are born."""
    o = ["siphon"]
    o += [f"a{k}_3" for k in ROUND]           # 29 -> 21: the arm tips
    o += [f"a{k}_2" for k in ROUND]           # 21 -> 13: the arms down to their webbed roots
    o += ["beak", "mantle"]                    # 13 -> 11: the sting, then the dome (the sac is still a closed bulb)
    o += [f"a{k}_1" for k in ROUND]           # 11 -> 3
    o += ["web", "sac"]                        # 3 -> 1: the crown is the last
    return o


ORDER = _order()
assert len(ORDER) == 29 and len(set(ORDER)) == 29

# How it moves (science and chosen numbers). An octopus jets as a squid does: the mantle's ring muscle squeezes the
# water out through the funnel, then the mantle springs open and refills; the squeeze takes about a third of the
# cycle (from memory, not looked up: Wells and O'Dor 1991, Jet propulsion and the evolution of the cephalopods, Bull.
# Mar. Sci. 49:419). This species also swims as the deep-webbed octopods do: the web opens wide on the refill and
# claps shut with the jet, so the arms fold in toward the axis and spread again (medusoid swimming; Villanueva et al.
# 1997, from memory). Chosen numbers: 0.25 Hz (a Giant's slow beat); the mantle opens to 1.05 and squeezes to 0.8 of
# its girth, the dome a tenth of a cycle before the sac; the web to 0.92 (no further, or its rim would leave the arm roots, which fold as rigid bodies); each arm folds in and out about its
# tangent by 0.18 rad as one rigid body (its reaches keep their waves; the joints stay shut), a fifth of a cycle after
# the mantle. The one-sine formula cannot send a wave down the arm without opening the joints, so the arm claps whole.
MOTION = {"kind": "pulse", "frequency_hz": 0.25, "squeeze_share": 0.33,
          "mantle": {"members": ["mantle", "sac"], "sq": [1.05, 0.8], "lag": [0.0, 0.1]},
          "crown": {"sq": [1.0, 0.94], "lag": 0.12},
          "web": {"sq": [1.03, 0.92], "lag": 0.15},
          "arms": {"chains": "arm*", "tilt": 0.18, "lag_cycles": 0.2,
                   "formula": "each arm turns as one rigid body about its tangent through its root's crystal by tilt cos(2 pi (f t - lag_cycles)); each reach's crystal is carried round that hinge (a = tilt (hinge x offset), lag = lag_cycles - 0.25), so the joints stay shut"},
          "source": "Wells and O'Dor 1991, Bull. Mar. Sci. 49:419 (jetting); Villanueva, Segonzac and Guerra 1997, Mar. Biol. 129:113 (medusoid web swimming); both from memory, not looked up; the numbers are chosen"}

COLONY = {"name": "Veil Octopus", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "nautilus",
          "premise": "A great finless bulb with two ringed eyes, and eight long arms joined by a veil of web, so it opens and claps shut like an umbrella as it jets.",
          "science": "Octopoda: a round mantle sac with no fins, eyes in raised sockets, eight arms joined at their roots by the interbrachial web; it jets mantle first and claps its web like a medusa.",
          "motion": MOTION}


def _body():
    """The axis members at their places (by place, never by count): the dome, the sac, the crown at the origin, the web, the beak."""
    items = [("mantle", "octopus_mantle", "body", S_MANTLE), ("sac", "octopus_sac", "body", S_MANTLE),
             ("crown", "octopus_head", "head", S_CROWN), ("web", "octopus_web", "body", S_WEB), ("beak", "octopus_beak", "tail", S_BEAK)]
    sts = CO.chain(items, name="body")
    dz = -sts[2]["p"][2]
    for st in sts:
        st["p"] = [st["p"][0], st["p"][1], round(st["p"][2] + dz, 2)]
    return {st["id"]: st for st in sts}


def layout(c):
    have = set(ORDER[29 - (c - 1):]) if c > 1 else set()
    body = _body()
    out = [body["crown"]] + [body[k] for k in ("mantle", "sac", "web", "beak") if k in have]
    if "siphon" in have:
        r, z, turn = SIPHON_AT
        t = math.radians(turn)
        out.append({"id": "siphon", "part": "octopus_siphon", "role": "body", "p": [0.0, round(-r * S_CROWN, 2), round(z * S_CROWN, 2)],
                    "q": CO.quat_facing((0.0, math.sin(t), math.cos(t)), (1.0, 0.0, 0.0)), "s": S_SIPHON, "chain": "siphon", "u": 0.0})
    web = body["web"]
    for k in range(len(ARM_AT)):
        n = sum(1 for i in range(1, REACHES + 1) if f"a{k}_{i}" in have)
        out += _arm(k, n, web)
    return out


def _arm_frame(k):
    """An arm's straight way (d), its outward normal in its own plane (o) and the tangent (t): the arm runs along d
    from the web's rim; its waves lie in the plane of d and o (the plane through the travel axis); t stands across it."""
    a = math.radians(ARM_AT[k] + ARM_SPIN)
    rad = (math.cos(a), math.sin(a), 0.0)
    tl = math.radians(ARM_TILT)
    d = (rad[0] * math.sin(tl), rad[1] * math.sin(tl), -math.cos(tl))
    t = (-math.sin(a), math.cos(a), 0.0)
    return rad, d, t


def _arm(k, n, web):
    """Arm k with its first n reaches: the webbed root as a chain member along d, then each wave reach set across its
    plane (its own z on t, its x along d) with its crystal at the wave's middle, so the waves join end to end."""
    if not n:
        return []
    a0 = math.radians(ARM_AT[k])
    rad0 = (math.cos(a0), math.sin(a0), 0.0)
    rad, d, t = _arm_frame(k)
    start = (rad0[0] * RIM[0] * S_WEB, rad0[1] * RIM[0] * S_WEB, web["p"][2] + RIM[1] * S_WEB)
    root = CO.chain([(f"a{k}_1", "octopus_arm", "limb" if n > 1 else "tail", ARM_ROOT)], start=start, back=d, side=rad,
                    name=f"arm{k}", first_at_start=False)
    out = list(root)
    at = CO.tail_point(root[0])
    w = math.radians(WAVE_TWIST)
    dxt = CO._cross(d, t)
    q = CO.quat_facing([t[j] * math.cos(w) + dxt[j] * math.sin(w) for j in range(3)], d)
    m = CO.quat_matrix(q)
    for i in range(2, n + 1):
        s = round(ARM_ROOT * ARM_TAPER ** (i - 1), 4)
        half = WAVE_L / 2 * s
        mid = [at[j] + d[j] * half for j in range(3)]
        p = [mid[j] - m[j][2] * WAVE_PLANE * s for j in range(3)]      # the crystal stands off the wave's plane by PLANE
        out.append({"id": f"a{k}_{i}", "part": "octopus_reach", "role": "limb" if i < n else "tail", "p": [round(v, 2) for v in p],
                    "q": q, "s": s, "chain": f"arm{k}", "u": 0.0})
        at = [mid[j] + d[j] * half for j in range(3)]
    for j, st in enumerate(out):
        st["u"] = round(j / max(1, len(out) - 1), 4)
    return out


def motion(c, sts):
    """Each station's share of the beat (colony.MOTION_FORMULA): the mantle squeezes dome then sac; the crown a little;
    the web claps shut; each arm folds in about its tangent, the fold running out to its tip joint by joint."""
    out, M, arms = {}, MOTION, {}
    for st in sts:
        if st["id"] in M["mantle"]["members"]:
            j = M["mantle"]["members"].index(st["id"])
            out[st["id"]] = {"sq": tuple(M["mantle"]["sq"]), "lag": M["mantle"]["lag"][j]}
        elif st["id"] == "crown":
            out["crown"] = {"sq": tuple(M["crown"]["sq"]), "lag": M["crown"]["lag"]}
        elif st["id"] == "web":
            out["web"] = {"sq": tuple(M["web"]["sq"]), "lag": M["web"]["lag"]}
        elif st["chain"].startswith("arm"):
            arms.setdefault(st["chain"], []).append(st)
    arm = M["arms"]
    for name, ch in arms.items():
        # the whole arm folds in about its root's crystal as one rigid body: every reach turns by the same angle about
        # the arm's tangent, and its crystal is carried round that hinge (a = tilt x (hinge x offset), a quarter cycle
        # from the turn), so no joint parts while the arm claps (the one-sine-a-station formula cannot send a wave
        # down a chain of rigid reaches without opening its joints; a rigid fold keeps them shut)
        k = int(name[3:])
        _, _, t = _arm_frame(k)
        root = min(ch, key=lambda st: int(st["id"].split("_")[1]))
        for st in ch:
            r = [st["p"][j] - root["p"][j] for j in range(3)]
            sweep = CO._cross(t, r)
            out[st["id"]] = {"a": tuple(arm["tilt"] * v for v in sweep), "lag": arm["lag_cycles"] - 0.25,
                             "tilt": arm["tilt"], "tilt_lag": arm["lag_cycles"], "hinge": t}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Charge", "Jade")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "octopus_mantle"}, "Mass", "Blue"),     # the dome: the bulk that parts the water
    ({"part": "octopus_sac"}, "Mass", "Gold"),        # the sac
    ({"part": "octopus_head"}, "Space", "Gold"),      # the crown and its lenses: it sees far
    ({"part": "octopus_web"}, "Space", "Jade"),       # the veil: an umbrella that spans
    ({"part": "octopus_beak"}, "Charge", "Ruby"),     # the venom point: the sting
    ({"part": "octopus_siphon"}, "Time", "Blue"),     # the funnel's jet: speed
    ({"part": "octopus_arm"}, "Charge", "Jade"),      # the webbed arm roots grip and strike
    ({"id": r"a\d_2"}, "Charge", "Ruby"),             # the middle reaches: suckers that hold
    ({"id": r"a\d_3"}, "Time", "Jade"),               # the quick curling tips
]
