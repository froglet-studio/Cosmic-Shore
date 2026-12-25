"""Star Manta (Giant: 20 to 30 crystals): a manta ray as wide as a cell: a vast diamond of wing built as a FAN of
broad membrane rays, two horns curling forward either side of a wide square mouth, and a thin whip of a tail.

THE REAL ANIMAL: the giant oceanic manta (Mobula birostris): a disc about twice as wide as it is long, the pectoral
fins fused to the head and trunk and stiffened by radial cartilages fanning from the shoulder to the margin, pointed
swept wingtips, a wide terminal mouth between two cephalic lobes (rolled, they are the "horns" of the devil rays),
and a thin tail about as long as the disc. It flies by slow, deep strokes of the whole fin (from memory, not looked
up). A child draws: a wide diamond with pointed corners, two horns at the front, a long thin tail.
THE HYPERSEA'S: one member a crystal, 30 at its top. Each wing is a FAN from one root at its front corner beside the
head (where a manta's radials spring from the shoulder girdle): four BROAD rays (parts/manta_vane.py, 19 degrees each)
tile it from the leading edge back to the trunk, every ray a sector of the fan from D to D + L out from the root, so
neighbours meet edge to edge whatever their lengths, and the leading edge is the first ray's own straight side. The
first ray carries a pointed cap (parts/manta_tip.py), the diamond's corner; the others stop with their corners on the
straight trailing edge (so the steps are dents, not teeth). Five slim radials (parts/manta_slat.py) lie over the
leading edge, the three seams and the root edge as bright ribs. The wing droops 9 degrees (a frown from ahead). The
mouth (parts/manta_mouth.py) is a wide square box at the very front; each horn is two paddle reaches
(parts/manta_horn.py) reaching ahead beside it and curling in, rolled 55 degrees out of the wing's plane (a curled
lobe: from ahead they flank the gape); the trunk (parts/manta_disc.py) is a flat lozenge narrowing to the tail with a
pelvic fin either side; the tail is four whip reaches, the last with the colony's sting (parts/manta_whip.py,
parts/manta_sting.py).
EXAGGERATED (Garrett: "exaggerated in just the right places"): the horns are longer than the mouth is wide; the mouth
is half the trunk's width and taller than the trunk is thick, so from ahead it is a square frame; the span is about
2.4 times the trunk's length. DELIBERATELY BONKERS: the sting at the whip's tip (a giant manta has no working barb)
and its size (a cell across).

WHAT WITHERS: the radial ribs (root edge, then the outer seams, then the leading edge) and the whip from its tip
(20: a full manta with one rib a wing and a two-reach whip); then the last ribs, the whip's middle, the horns' tips,
the two rear broad rays, so at 11 it is the trunk, the mouth, a horn stub either side, a stub of whip and a swept
pointed wing of two broad rays and the cap: still a manta (the wing, horns and mouth are the silhouette's nouns, so
they stay longest). Below that the caps, the whip, the horns, the mouth and the broad rays; the trunk is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

# ---- the body chain: mouth, trunk, tail (scales by place, chosen)
BODY = [("mouth", "manta_mouth", "head", 8.0), ("disc", "manta_disc", "body", 15.0),
        ("t1", "manta_whip", "tail", 5.0), ("t2", "manta_whip", "tail", 4.0), ("t3", "manta_whip", "tail", 3.2), ("t4", "manta_sting", "tail", 2.56)]
# ---- the wing: a fan from one root at the wing's front corner, beside the head (the shoulder girdle)
D_R = 24.0                     # a ray's start out from the root, at scale 1 (parts/manta_vane.py D; the slat shares it)
L_R = 126.0                    # its length (parts/manta_vane.py L): it ends at D_R + L_R
DT, LT, POINT = 96.0, 6.0, 40.0   # the tip cap's sector start, square band and point (parts/manta_tip.py)
VANE, SLAT = 9.5, 3.0          # the broad ray's and the slat's half-angles, degrees (the parts' HALF)
VANES = ["v0", "v1", "v2", "v3"]   # broad rays from the leading edge back: v0 carries the tip cap
SLATS = ["s0", "s1", "s2", "s3", "s4"]   # ribs: on the leading edge, on the three seams, on the root edge
ROOT = (0.45, 0.09)            # the fan's root: this share of the trunk's half-width out, this share of its length back
SWEEP = 18.0                   # degrees the leading edge sweeps back from straight out (chosen)
TIP_R = 1100.0                 # how far the wingtip's point is from the root (chosen: span about a cell)
B_AT = (0.62, 0.72)            # the trailing edge meets the trunk here: share of its half-width out, share of its length back
ANHEDRAL = 9.0                 # degrees each wing's plane droops from the trunk's: a shallow frown from ahead (chosen)
# ---- the horns: two reaches each, tip first; scales grow by the paddle's GROW toward the root (parts/manta_horn.py)
HORN = [("h2", 3.2, -22.0), ("h1", 4.0, 2.0)]   # (key, scale, degrees from straight ahead, + outward)
HORN_ROLL = 55.0               # degrees each horn's paddle is rolled out of the wings' plane (a curled lobe): from ahead the
                               # two horns flank the mouth as a slanted pair, from above they still show their width (chosen)
HORN_AT = (1.02, 0.35)         # the horn's root: share of the mouth's half-width out, share of its depth back

MOUTH_W, DISC_W, DISC_L = 21.0, 22.0, 52.0     # the mouth's and trunk's half-widths and the trunk's length at scale 1 (the parts' own numbers)


def _d(ang, sign):
    a = math.radians(ang)
    return [sign * math.cos(a), 0.0, math.sin(a)]


def _hit(o, d, a, b):
    """Distance along d from o to segment a-b in the x-z plane, or None."""
    ex, ez = b[0] - a[0], b[2] - a[2]
    den = d[0] * ez - d[2] * ex
    if abs(den) < 1e-9:
        return None
    t = ((a[0] - o[0]) * ez - (a[2] - o[2]) * ex) / den
    u = ((a[0] - o[0]) * d[2] - (a[2] - o[2]) * d[0]) / den
    return t if t > 0 and -1e-6 <= u <= 1 + 1e-6 else None


def _reach(root, ang, half, sign, edge):
    """How far a ray reaches: its square end's two corners and its middle all stay inside the edge, so the outline's
    outermost points (the corners) lie ON the diamond's edge and the steps between rays are dents, not teeth."""
    best = None
    for off in (-half, 0.0, half):
        d = _d(ang + off, sign)
        r = min(x for x in (_hit(root, d, edge[j], edge[j + 1]) for j in range(len(edge) - 1)) if x is not None)
        r *= math.cos(math.radians(off))
        best = r if best is None else min(best, r)
    return best


def _droop(v, sign):
    """A vector in a flat wing's plane, turned about the travel axis so the wing droops outward by ANHEDRAL."""
    c, s = math.cos(math.radians(ANHEDRAL)), -sign * math.sin(math.radians(ANHEDRAL))
    return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]]


def _ray(root, ang, sign, s, r_at, key, part, chain, u):
    d = _droop(_d(ang, sign), sign)
    side = _droop([-math.sin(math.radians(ang)), 0.0, sign * math.cos(math.radians(ang))], sign)
    return {"id": key, "part": part, "role": "limb", "p": [round(root[c] + d[c] * r_at, 2) for c in range(3)],
            "q": CO.quat_facing([-c for c in d], side), "s": round(s, 4), "chain": chain, "u": u}


def _full():
    body = CO.chain([(k, p, r, s) for k, p, r, s in BODY], name="body")
    by = {st["id"]: st for st in body}
    mouth, disc = by["mouth"], by["disc"]
    out = list(body)
    for sign, sd in ((1, "r"), (-1, "l")):
        root = [sign * ROOT[0] * DISC_W * disc["s"], 0.0, disc["p"][2] - ROOT[1] * DISC_L * disc["s"]]
        lead = -SWEEP
        vc = [lead - VANE - 2 * VANE * i for i in range(len(VANES))]          # broad rays' centre angles
        s_cap = TIP_R / (DT + LT + POINT)
        r0 = DT * s_cap                                                       # the tip ray stops where its cap starts
        d0 = _d(vc[0], sign)
        perp = [-d0[2] * sign, 0.0, d0[0] * sign]
        hw = math.tan(math.radians(VANE)) * (DT + LT) * s_cap
        corner_b = [root[c] + d0[c] * (DT + LT) * s_cap - perp[c] * hw for c in range(3)]
        B = [sign * B_AT[0] * DISC_W * disc["s"], 0.0, disc["p"][2] - B_AT[1] * DISC_L * disc["s"]]
        far = [2 * B[0] - corner_b[0], 0.0, 2 * B[2] - corner_b[2]]          # the trailing edge runs on past B
        edge = [corner_b, B, far]
        reach = [r0] + [_reach(root, vc[i], VANE, sign, edge) for i in range(1, len(VANES))]
        for i, key in enumerate(VANES):
            st = _ray(root, vc[i], sign, reach[i] / (D_R + L_R), D_R * reach[i] / (D_R + L_R), key + sd, "manta_vane", f"wing{sd}", round(i / 4, 4))
            out.append(st)
        out.append(_ray(root, vc[0], sign, s_cap, DT * s_cap, "cap" + sd, "manta_tip", f"wing{sd}", 0.0))
        seams = [lead - 2 * VANE * i for i in range(len(VANES) + 1)]          # the leading edge, the three seams, the root edge
        sreach = [reach[0]] + [min(reach[i - 1], reach[i]) for i in range(1, len(VANES))] + [reach[-1]]
        for i, key in enumerate(SLATS):
            r = sreach[i] * 0.985
            out.append(_ray(root, seams[i], sign, r / (D_R + L_R), 2 * D_R * r / (D_R + L_R), key + sd, "manta_slat", f"rib{sd}", round(i / 4, 4)))
        # the horn: built back from its root beside the mouth, tip reach first in the list
        M = [sign * HORN_AT[0] * MOUTH_W * mouth["s"], 0.0, mouth["p"][2] - HORN_AT[1] * 12.0 * mouth["s"]]
        horn = CO.load_part("manta_horn")
        at, sts = M, []
        for key, s, ang in reversed(HORN):                  # root reach first
            f = [sign * math.sin(math.radians(ang)), 0.0, math.cos(math.radians(ang))]
            p = [at[c] + f[c] * horn["rear"] * s for c in range(3)]
            sts.append({"id": key + sd, "part": "manta_horn", "role": "limb", "p": [round(v, 2) for v in p],
                        "q": CO.quat_facing(f, [math.cos(math.radians(HORN_ROLL)) * f[2], sign * math.sin(math.radians(HORN_ROLL)),
                                                -math.cos(math.radians(HORN_ROLL)) * f[0]]), "s": s, "chain": f"horn{sd}", "u": 0.0})
            at = [p[c] + f[c] * (horn["front"] - horn["nest"]) * s for c in range(3)]
        for j, st in enumerate(sts):
            st["u"] = round(j / (len(sts) - 1), 4)
        out += sts
    return out


FULL = _full()
BY_ID = {st["id"]: st for st in FULL}


def _pair(k):
    return [k + "r", k + "l"]


ORDER = (["t4"] + _pair("s4") + _pair("s1") + _pair("s3") + ["t3"] + _pair("s0")                    # 30 -> 20
         + _pair("s2") + ["t2"] + _pair("h2") + _pair("v3") + _pair("v2")                                # 20 -> 11
         + _pair("cap") + ["t1"] + _pair("h1") + ["mouth"] + _pair("v0") + _pair("v1"))                   # 11 -> 1: the trunk last
assert len(ORDER) == 29 and len(set(ORDER)) == 29 and set(ORDER) == set(BY_ID) - {"disc"}, sorted(set(BY_ID) ^ set(ORDER))

# How it moves (science). Mantas fly underwater by OSCILLATORY (flapping) pectoral fins, the mode of the pelagic rays,
# where bottom rays pass waves down an undulating fin; the stroke is slow, a manta's fin beats roughly once every two to
# three seconds while cruising, with a large tip excursion (Rosenberger 2001, J. Exp. Biol. 204:379, batoid swimming
# modes; Fish et al. 2016, on manta fin kinematics; the beat period and amplitude from memory, not looked up).
# A cell-wide manta beats at 0.2 Hz (chosen). The formula's tilt_lag lets a station's tilt run IN STEP with its heave
# (tilt_lag = lag + 0.25), so the wing is a RIGID FLAP: every member of a wing turns by flap_rad about one hinge line,
# parallel to the travel axis through the fan's root, and its crystal heaves by exactly what that turn moves it
# (flap_rad x the hinge cross its offset from the root); both wings rise together. The trunk recoils against the stroke
# (it heaves the other way, trunk_heave u); the mouth and horns ride with it; the whip trails: each reach rides the
# tail point of the one ahead (solved joint by joint) and pitches a little more, so a wave runs down it.
# Limit: the heave is a straight sine, so a crystal does not draw in toward the hinge as the wing turns (1 - cos);
# at flap_rad 0.3 the cap's crystal, 715 u out, stands about 30 u proud of its ray at the top and bottom of a stroke.
MOTION = {"kind": "flap", "frequency_hz": 0.2, "squeeze_share": 0.5,
          "wings": {"flap_rad": 0.3, "formula": "every wing member: tilt flap_rad about the axis (0, 0, side) with tilt_lag = lag + 0.25 "
                                                 "(tilt in step with heave); heave a = flap_rad (axis x (p - root)) + the trunk's heave: a rigid flap "
                                                 "about the fan's root line"},
          "trunk_heave": 22.0,
          "tail": {"pitch_rad": [0.08, 0.14, 0.2, 0.26], "lag_step": 0.08,
                   "formula": "each whip reach heaves with the tail point of the reach ahead (amplitude and lag solved) and pitches by "
                              "pitch_rad[reach] about its own side axis, so the whip trails the stroke as a wave"},
          "source": "Rosenberger 2001, J. Exp. Biol. 204:379 (oscillatory batoid swimming); the beat and amplitude from memory, "
                    "not looked up; 0.2 Hz, flap_rad, trunk_heave and the tail's pitches chosen"}

COLONY = {"name": "Star Manta", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "great_hammerhead",
          "premise": "A manta ray as wide as a cell: a vast diamond of wing built as a fan of broad membrane rays, two horns curling "
                     "forward beside a wide square mouth, and a whip of a tail, flying on slow deep strokes.",
          "science": "Mantas fly by flapping (oscillatory) pectoral fins stiffened by fanned radial cartilages, unlike the undulating "
                     "fins of bottom rays (Rosenberger 2001, J. Exp. Biol. 204:379; from memory, not looked up).",
          "motion": MOTION}


def layout(c):
    have = set(ORDER[29 - (c - 1):]) if c > 1 else set()
    have.add("disc")
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in FULL if st["id"] in have]


EXPRESSES = ("Space", "Ruby")
RECIPE = [
    ({"part": "manta_vane"}, "Space", "Ruby"),          # the four broad rays: the wing itself, ruby
    ({"part": "manta_tip"}, "Space", "Ruby"),           # the wingtip's point
    ({"part": "manta_slat"}, "Space", "Blue"),          # the radial ribs over the seams: the wing's blue lights
    ({"part": "manta_horn"}, "Charge", "Ruby"),         # the horns
    ({"part": "manta_mouth"}, "Charge", "Gold"),        # the gape
    ({"part": "manta_sting"}, "Charge", "Gold"),        # the sting
    ({"part": "manta_whip"}, "Time", "Gold"),           # the trailing whip
    ({"part": "manta_disc"}, "Mass", "Jade"),           # the trunk
]


def _axis(st):
    m = CO.quat_matrix(st["q"])
    return [m[0][2], m[1][2], m[2][2]]                 # the member's own +z (it runs out along -z)


def _ride(a, lag, tilt, hinge, r):
    """The heave (amplitude, lag) a point r from a moving station's crystal makes when its tilt leads its heave by a
    quarter cycle (tilt_lag = lag): its crystal heaves a sin(2 pi x) and its turn moves r by tilt (hinge x r) cos(2 pi x)."""
    k = tilt * CO._cross(hinge, r)[1]
    return math.hypot(a, k), lag - math.atan2(k, a) / (2 * math.pi)


def _roots():
    disc = BY_ID["disc"]
    return {sg: [sg * ROOT[0] * DISC_W * disc["s"], 0.0, disc["p"][2] - ROOT[1] * DISC_L * disc["s"]] for sg in (1, -1)}


def _solve():
    out, w = {}, MOTION["wings"]
    trunk = -MOTION["trunk_heave"]
    roots = _roots()
    for st in FULL:
        if st["chain"].startswith(("wing", "rib")):
            sg = 1 if st["id"].endswith("r") else -1
            h = [0.0, 0.0, float(sg)]
            off = [st["p"][c] - roots[sg][c] for c in range(3)]
            mv = CO._cross(h, off)
            out[st["id"]] = {"a": (w["flap_rad"] * mv[0], w["flap_rad"] * mv[1] + trunk, w["flap_rad"] * mv[2]), "lag": 0.0,
                             "tilt": w["flap_rad"], "tilt_lag": 0.25, "hinge": h}
        elif st["chain"].startswith("horn") or st["id"] in ("mouth", "disc"):
            out[st["id"]] = {"a": (0.0, trunk, 0.0), "lag": 0.0}
    prev, amp, lag = BY_ID["disc"], abs(trunk), 0.5      # the trunk's heave, -22 sin(x) = 22 sin(x - 0.5)
    pm = {"a": (0.0, amp, 0.0), "lag": lag, "tilt": 0.0, "hinge": (1.0, 0.0, 0.0)}
    for i, key in enumerate(("t1", "t2", "t3", "t4")):
        st = BY_ID[key]
        r = [st["p"][c] - prev["p"][c] for c in range(3)] if prev is BY_ID["disc"] else [CO.tail_point(prev)[c] - prev["p"][c] for c in range(3)]
        if prev is BY_ID["disc"]:
            amp_i, lag_i = pm["a"][1], pm["lag"]
        else:
            amp_i, lag_i = _ride(pm["a"][1], pm["lag"], pm["tilt"], pm["hinge"], r)
        pm = {"a": (0.0, amp_i, 0.0), "lag": lag_i, "tilt": MOTION["tail"]["pitch_rad"][i], "hinge": (1.0, 0.0, 0.0)}
        out[key] = dict(pm)
        prev = st
    return out


def motion(c, sts):
    return {st["id"]: MOVES[st["id"]] for st in sts if st["id"] in MOVES}


MOVES = _solve()

