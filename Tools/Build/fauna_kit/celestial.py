#!/usr/bin/env python3
"""The celestial laws of a fauna body, checked on its SPEC before anything is built.

    python3 Tools/Build/fauna_kit/celestial.py bee           # check Tools/Build/fauna_kit/specs/bee.py
    python3 Tools/Build/fauna_kit/celestial.py --all         # every spec
    python3 Tools/Build/fauna_kit/celestial.py --self-test   # every law fires on a planted defect

A Cosmic Shore creature is a celestial, Etherion-based lifeform, not an Earth animal (Garrett, 2026-11-01: "fauna
have rules like bodies made of spindles that are wireframe inspired structures suitable for the space element to make
thinner. there must be a long skinny danger prism as a stinger. other health prisms around its body. it isn't actually
a bee. it is a celestial etherion based life form. it doesn't really have a sense of up"). The /fauna-creation skill
holds the laws and where each comes from; this file is the part of it that can say no.

A spec is a Python module with SPEC = {...} (see specs/bee.py for the schema). Coordinates are world units at a root
scale of 1, the heart (the Etherion crystal, 3.55 across) at the origin, the creature travelling along +z. The checker
is a READER: it writes nothing.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.join(HERE, "specs")

HEART_WORLD = 3.55          # ElementalCrystalSetSO.CrystalWorldScale: every heart is one size (ECOSYSTEM.md section 64)
HEART_CLEAR = 2.55          # a heart's clearance to prism boxes (ECOSYSTEM_DESIGN_PRINCIPLES, FL section 5.1)
MASS_SWING = 12.44          # ElementalArmour.HeartSwingClearance: a Mass heart's swing to every plain prism's shield
SPACE_OVER_MASS = 1.6477    # FaunaElementalForm.SpaceLengthOverMass
PRISM_MIN, PRISM_MAX = 0.5, 10.0   # PrismScaleAnimator's per-axis window; outside it a prism needs SeatAuthoredSize
STINGER_ASPECT = 6.0        # "long skinny": the long axis at least this many times the thickest cross axis
STINGER_MIN_LENGTH = 4.0
ROOT_REACH = 1.5            # a spindle's root must start within this of its parent's segment (or of the heart)
PRISM_REACH = 2.5           # a body prism's nearest point must lie within this of its own spindle's centreline
TERRESTRIAL = ("leg", "belly", "back", "dorsal", "ventral", "eye", "antenna", "foot", "feet", "head", "torso",
               "thorax", "abdomen", "wing")   # Earth anatomy; a celestial body names its parts by what they are
ELEMENTS = ("Charge", "Mass", "Space", "Time")
PRISM_STATES = ("health", "danger")   # L4: a lifeform's prism is a health prism in a plain or a danger state (shield is a third, set by element)
# Garrett 2026-11-01: "time makes them faster, but it is the base essentially". Time is the base body (scale 1), moving
# faster by the shipped tadpole's Time:base speed band (15-20 against 10-15 u/s, midpoints 17.5 / 12.5).
TIME_SPEED = 1.4


# ------------------------------------------------------------------ geometry

def sub(a, b): return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
def add(a, b): return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
def mul(a, s): return [a[0] * s, a[1] * s, a[2] * s]
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a)
    return [a[0] / n, a[1] / n, a[2] / n] if n > 1e-9 else [0.0, 0.0, 1.0]


def seg_dist(p, a, b):
    """Distance from p to the segment a-b."""
    ab = sub(b, a)
    t = max(0.0, min(1.0, dot(sub(p, a), ab) / max(dot(ab, ab), 1e-12)))
    return norm(sub(p, add(a, mul(ab, t))))


def frame(axis):
    """An orthonormal (right, up, forward) with forward = axis. The up is ARBITRARY: a celestial body has none."""
    f = unit(axis)
    helper = [0.0, 1.0, 0.0] if abs(f[1]) < 0.9 else [1.0, 0.0, 0.0]
    r = unit(cross(helper, f))
    u = cross(f, r)
    return r, u, f


def oriented(forward, at):
    """(right, up, forward) with the up RADIAL: the direction from the travel axis out to `at`, square to forward. A
    part repeated round the axis then turns with it, so the n copies are exact copies (L6). A part ON the axis (no
    radial) takes the arbitrary frame. The builder (build.py) poses every spindle and prism with this same rule."""
    f = unit(forward)
    radial = [at[0], at[1], 0.0]
    radial = sub(radial, mul(f, dot(radial, f)))
    if norm(radial) < 1e-6:
        return frame(forward)
    u = unit(radial)
    r = cross(u, f)
    return r, u, f


def prism_frame(p):
    return oriented(p["axis"], p["at"])


def spindle_frame(s):
    """A spindle's local +z points from its tip back to its root: the braid mesh trails along its own -z."""
    mid = [(s["from"][i] + s["to"][i]) / 2 for i in range(3)]
    return oriented(sub(s["from"], s["to"]), mid)


def box_axes(p):
    r, u, f = prism_frame(p)
    half = [p["size"][0] / 2, p["size"][1] / 2, p["size"][2] / 2]
    return [r, u, f], half


def obb_overlap(p, q, slack=0.0):
    """Separating-axis test for two prisms' oriented boxes (each sized along its own frame)."""
    A, ha = box_axes(p)
    B, hb = box_axes(q)
    t = sub(q["at"], p["at"])
    axes = A + B + [cross(a, b) for a in A for b in B]
    for L in axes:
        if norm(L) < 1e-9:
            continue
        L = unit(L)
        ra = sum(ha[i] * abs(dot(A[i], L)) for i in range(3))
        rb = sum(hb[i] * abs(dot(B[i], L)) for i in range(3))
        if abs(dot(t, L)) > ra + rb - slack:
            return False
    return True


def box_corners(p):
    A, h = box_axes(p)
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                out.append(add(p["at"], add(mul(A[0], sx * h[0]), add(mul(A[1], sy * h[1]), mul(A[2], sz * h[2])))))
    return out


def box_point_dist(p, x):
    """Distance from point x to the prism's box (0 inside)."""
    A, h = box_axes(p)
    d = sub(x, p["at"])
    acc = 0.0
    for i in range(3):
        c = dot(d, A[i])
        e = max(0.0, abs(c) - h[i])
        acc += e * e
    return math.sqrt(acc)


def tri_point_dist(p, a, b, c):
    """Exact distance from p to the triangle abc (Ericson, Real-Time Collision Detection 5.1.5)."""
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return norm(ap)
    bp = sub(p, b)
    d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return norm(bp)
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return norm(sub(p, add(a, mul(ab, d1 / (d1 - d3)))))
    cp = sub(p, c)
    d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return norm(cp)
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        return norm(sub(p, add(a, mul(ac, d2 / (d2 - d6)))))
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        return norm(sub(p, add(b, mul(sub(c, b), (d4 - d3) / ((d4 - d3) + (d5 - d6))))))
    den = 1.0 / (va + vb + vc)
    return norm(sub(p, add(a, add(mul(ab, vb * den), mul(ac, vc * den)))))


SHIELD_SEMI_AXIS = 3.0   # OctahedronMeshGenerator.CIRCUMSCRIBING_SCALE on the box HALF-extents: a shield reaches 1.5 x the size


def shield_dist(p, x):
    """Distance from x to prism p's SHIELD: the octahedron whose vertices sit on the box's axes at 3 x the half-extents
    (/ecology 2.6, "a SHIELD's size is not the prism's size"). 0 inside."""
    A, h = box_axes(p)
    d = sub(x, p["at"])
    if sum(abs(dot(d, A[i])) / (SHIELD_SEMI_AXIS * h[i]) for i in range(3)) <= 1.0:
        return 0.0
    v = []
    for i in range(3):
        for sgn in (-1, 1):
            v.append(add(p["at"], mul(A[i], sgn * SHIELD_SEMI_AXIS * h[i])))
    return min(tri_point_dist(x, v[0 + sx], v[2 + sy], v[4 + sz]) for sx in (0, 1) for sy in (0, 1) for sz in (0, 1))


def rot_z(v, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]


# ------------------------------------------------------------------ the laws

def polyline(s):
    """A spindle's centreline as points: its `path` when it is grown, else its two ends."""
    return s["path"] if s.get("path") else [s["from"], s["to"]]


def line_dist(p, s):
    pts = polyline(s)
    return min(seg_dist(p, a, b) for a, b in zip(pts, pts[1:]))


# Relaxed by Garrett, 2026-11-16 ("Relax the fauna rules a bit, so you can get us some fauna that are more lifelike"):
# L1 wire may reach ahead of the heart by a `lead` the spec states (a quarter of the body's length at most: a bell
#    over the Etherion, lobes round a mouth); prisms still trail it.
# L2 a limb may be GROWN (organic.py: curved, tapered, woven wire and membranes), not only the straight braid.
# L6 a body may be two-fold: flat, with two identical faces. It still has no up.
LEAD_SHARE = 0.25
MIN_SYMMETRY = 2


def check(spec):
    """Every law the spec breaks, as plain sentences (empty = celestial)."""
    errs = []
    want = lambda cond, msg: (None if cond else errs.append(msg))
    spindles = {s["name"]: s for s in spec.get("spindles", [])}
    prisms = spec.get("prisms", [])
    heart_r = HEART_WORLD / 2

    # L1 the Etherion heart leads; the body trails behind it
    body_len = -min([q[2] for s in spindles.values() for q in polyline(s)] + [0.0])
    lead = float(spec.get("lead", 0.0))
    want(lead <= LEAD_SHARE * body_len + 1e-6, f"L1 lead {lead} is more than a quarter of the body's length ({body_len:.1f})")
    for s in spindles.values():
        want(max(q[2] for q in polyline(s)) <= lead + 1e-6,
             f"L1 spindle '{s['name']}' reaches {max(q[2] for q in polyline(s)):.2f} ahead of the heart: the Etherion leads "
             f"(a spec may state a `lead`, a quarter of the body's length at most)")
    for p in prisms:
        ahead = max(c[2] for c in box_corners(p))
        want(ahead <= -heart_r, f"L1 prism '{p['name']}' reaches ahead of the heart's back face: the body trails the heart")
        want(box_point_dist(p, [0, 0, 0]) >= heart_r + HEART_CLEAR - 1e-6,
             f"L1 prism '{p['name']}' is within {heart_r + HEART_CLEAR:.2f} u of the heart's centre (radius + {HEART_CLEAR} clearance)")

    # L2 the body is a wireframe of spindles, every one with a spindle path back to the heart
    want(len(spindles) >= 3, f"L2 the body has {len(spindles)} spindles: a celestial body is a wireframe of spindles (3 at least)")
    for s in spindles.values():
        want(s.get("mesh", "braid") in ("braid", "grown"), f"L2 spindle '{s['name']}' is neither the braid nor grown wire")
        par = s.get("parent")
        if par is None:
            want(norm(s["from"]) <= heart_r + ROOT_REACH,
                 f"L2 root spindle '{s['name']}' starts {norm(s['from']):.2f} u from the heart: a root grows from the Etherion")
            continue
        if par not in spindles:
            errs.append(f"L2 spindle '{s['name']}' names a parent '{par}' that does not exist")
            continue
        P = spindles[par]
        want(line_dist(s["from"], P) <= ROOT_REACH,
             f"L2 spindle '{s['name']}' does not start on its parent '{par}': every limb has a spindle path to the heart")
    seen = set()
    for s in spindles.values():   # no cycles
        chain, cur = set(), s["name"]
        while cur is not None and cur in spindles:
            if cur in chain:
                errs.append(f"L2 spindle '{s['name']}' sits in a parent cycle")
                break
            chain.add(cur)
            cur = spindles[cur].get("parent")
        seen |= chain
    want(not any(s.get("solid_skin") for s in spindles.values()) and not spec.get("model"),
         "L2 the body carries a solid model skin: a celestial body is spindles and prisms, not a sculpted mesh")

    # L3 every prism rides its own spindle (a DIRECT child, so it sways with the limb)
    for p in prisms:
        s = spindles.get(p.get("spindle"))
        if not s:
            errs.append(f"L3 prism '{p['name']}' names no spindle: a body prism is a direct child of the limb it rides")
            continue
        near = min(line_dist(c, s) for c in box_corners(p) + [p["at"]])
        want(near <= PRISM_REACH, f"L3 prism '{p['name']}' is {near:.2f} u from its spindle '{s['name']}': it must sit on its limb")

    # L4 every prism on a lifeform is a health prism (Garrett 2026-12-13: "all prisms on a lifeform should be
    # healthprisms, regardless of shield or danger state"). 'danger' is a STATE a health prism is in (the stinger, a
    # Charge form), as a shield is; no count is required. Trail prisms are not a lifeform's prisms and never appear here.
    want(len(prisms) >= 1, "L4 the body has no prisms: its prisms are its conserved mass and its killable surface")
    for p in prisms:
        want(p.get("kind") in PRISM_STATES,
             f"L4 prism '{p.get('name')}' is kind '{p.get('kind')}': every prism on a lifeform is a health prism, in one of the states {PRISM_STATES}")

    # L5 the stinger: one long skinny authored danger prism at the trailing extremity, on a terminal limb
    danger = [p for p in prisms if p.get("kind") == "danger"]
    stingers = [p for p in danger if p.get("role") == "stinger"]
    want(len(stingers) >= 1, "L5 no stinger: a celestial lifeform carries a long skinny danger prism as its stinger (role 'stinger')")
    tail_z = min(min(c[2] for c in box_corners(p)) for p in prisms) if prisms else 0.0
    for st in stingers:
        long_axis = st["size"][2]
        thick = max(st["size"][0], st["size"][1])
        want(long_axis >= STINGER_MIN_LENGTH and long_axis >= STINGER_ASPECT * thick,
             f"L5 stinger '{st['name']}' is {st['size']}: long and skinny means length >= {STINGER_MIN_LENGTH} and >= {STINGER_ASPECT}x its thickness")
        want(abs(min(c[2] for c in box_corners(st)) - tail_z) <= 1e-6 or st.get("weapon_at") == "front",
             f"L5 stinger '{st['name']}' is not the trailing extremity (the body's last point)")
        lim = spindles.get(st.get("spindle"))
        if lim:
            kids = [s for s in spindles.values() if s.get("parent") == lim["name"]]
            want(not kids, f"L5 stinger '{st['name']}' rides '{lim['name']}', which has child limbs: a stinger is on a terminal limb")
    for p in prisms:   # the scale animator's window
        out = [v for v in p["size"] if v < PRISM_MIN or v > PRISM_MAX]
        want(not out or p.get("seat_authored"),
             f"L5 prism '{p['name']}' has an axis outside [{PRISM_MIN}, {PRISM_MAX}] {p['size']}: set seat_authored (Fauna.SeatAuthoredSize) or resize")
    want(spec.get("mouth") in ("none", "stinger", "front"),
         "L5 'mouth' is not declared: LightFauna puts the mouth at the authored-danger centroid, so a stinger-only body says where it feeds (none / stinger / front)")

    # L6 no sense of up: the body is n-fold symmetric about its travel axis, n >= 3
    n = spec.get("symmetry", 0)
    want(n >= MIN_SYMMETRY, f"L6 symmetry {n}: a celestial body has no up, so it repeats round its travel axis (twice at least: two identical faces)")
    if n >= MIN_SYMMETRY:
        ang = 2 * math.pi / n
        pts = [("s", q) for s in spindles.values() for q in polyline(s)] + \
              [(p.get("kind"), p["at"]) for p in prisms]
        for kind, x in pts:
            y = rot_z(x, ang)
            match = any(k == kind and norm(sub(y, z)) <= 0.05 for k, z in pts)
            want(match, f"L6 {kind} point {[round(v, 2) for v in x]} has no partner {360 / n:.0f} degrees round the axis: the body must not have an up")
    want(spec.get("steering_up") == "carried",
         "L6 steering_up is not 'carried': the species steers with a carried (parallel-transported) up, never Vector3.up")

    # L7 prisms never interpenetrate (spindles may pass through anything)
    for i in range(len(prisms)):
        for j in range(i + 1, len(prisms)):
            want(not obb_overlap(prisms[i], prisms[j], slack=1e-4),
                 f"L7 prisms '{prisms[i]['name']}' and '{prisms[j]['name']}' interpenetrate: fit them flush (shrink minimally, keep the count)")

    # L8 the element law is written down for every element
    el = spec.get("elements", {})
    for e in ELEMENTS:
        want(e in el, f"L8 the element table has no {e} row: every species states its four forms")
    if "Space" in el:
        want(el["Space"].get("erode_spindle") is True and abs(el["Space"].get("span_over_mass", 0) - SPACE_OVER_MASS) < 1e-3,
             f"L8 Space must erode its spindles and out-span Mass by {SPACE_OVER_MASS} (FaunaElementalForm)")
        # Garrett 2026-11-01: "the stinger can thin on space. the stinger is just a danger prism" - no exception
        want(el["Space"].get("stinger_thins", True) is True,
             "L8 Space: the stinger thins like every prism (a stinger is just a danger prism; Fauna.ErodeSpindle has no danger exception)")
    if "Time" in el:
        want(abs(el["Time"].get("body_scale", 0) - 1.0) < 1e-6,
             "L8 Time is the base body (body_scale 1): Time makes a creature faster, not bigger or smaller")
        want(abs(el["Time"].get("speed_scale", 1.0) - TIME_SPEED) < 1e-6,
             f"L8 Time moves {TIME_SPEED} x the base speed band (the tadpole's Time:base); say speed_scale {TIME_SPEED}")
    if "Mass" in el:
        plain = [p for p in prisms if p.get("kind") == "health"]
        # the body grows with the root and the heart does not: k x (distance at root scale 1) must reach the swing
        need = max(MASS_SWING / max(shield_dist(p, [0, 0, 0]), 1e-9) for p in plain) if plain else 1.0
        want(el["Mass"].get("body_scale", 0) >= need - 1e-3,
             f"L8 Mass body_scale {el['Mass'].get('body_scale')} is under {need:.3f}: a Mass heart's swing needs {MASS_SWING} u "
             f"(ElementalArmour.HeartSwingClearance) to every shield octahedron (1.5 x a prism's size)")
        want(el["Mass"].get("body_scale", 0) >= 1.0 - 1e-6,
             f"L8 Mass body_scale {el['Mass'].get('body_scale')} is under 1: Mass has SIZE (Docs/ECOSYSTEM.md 64.8); a body is grown "
             "to hold the heart's swing, never shrunk to it")
        if "Space" in el:
            want(abs(el["Space"].get("body_scale", 0) - el["Mass"].get("body_scale", 0) * SPACE_OVER_MASS) < 1e-3,
                 f"L8 Space body_scale must be Mass's x {SPACE_OVER_MASS} (= {el['Mass'].get('body_scale', 0) * SPACE_OVER_MASS:.4f})")
    if "Charge" in el:
        want(el["Charge"].get("all_danger") is True, "L8 Charge: every body prism is danger (Fauna.ArmourBody)")

    # L9 names: no Earth anatomy
    for thing in list(spindles.values()) + prisms:
        low = thing["name"].lower()
        bad = [w for w in TERRESTRIAL if w in low]
        if bad:
            errs.append(f"L9 part '{thing['name']}' is named for Earth anatomy ({bad[0]}): name it for what it is in the HyperSea")

    # L11 what a rider gets (the Jewel Wasp possesses any creature): the numbers its possession reads, and an attack
    # the body can actually play. FaunaAttackDriver whips a body whose hub carries three limb chains or more and
    # lunges any other, whatever the spec hopes; a species with an attack of its own (the worm's lunge) says 'charge'.
    pos = spec.get("possession")
    want(isinstance(pos, dict), "L11 no possession block: say what a rider gets (top_speed, mouth_reach, attack)")
    if isinstance(pos, dict):
        want(pos.get("top_speed", 0) > 0 and pos.get("mouth_reach", 0) > 0,
             "L11 possession needs top_speed (Fauna.PossessionTopSpeed, u/s) and mouth_reach (PossessionMouthReach, u)")
        want(pos.get("attack") in ("whip", "lunge", "charge"), "L11 possession.attack is whip, lunge or charge (its own)")
        limbs = limb_chains(spec)
        if pos.get("attack") == "whip":
            want(limbs >= 3, f"L11 attack 'whip' but the body has {limbs} limb chain(s) under one hub: the game whips three or "
                             "more (FaunaAttackDriver.Scan) and lunges anything else")
        if pos.get("attack") == "lunge":
            want(limbs < 3, f"L11 attack 'lunge' but the body has {limbs} limb chains under one hub: the game will whip it")
        want(pos.get("for") in (None, "duel", "brawl", "siege", "graze", "sprint", "slalom"),
             "L11 possession.for names the lab column the creature is designed to win (duel / brawl / siege / graze / sprint / slalom)")

    # L10 the premise and the role are written
    want(bool(spec.get("premise")), "L10 no premise: say what this lifeform is and the feeling it is for")
    want(spec.get("role") in ("herbivore", "predator", "pollinator", "omnivore"), "L10 no role (herbivore / predator / pollinator / omnivore)")
    return errs


def sliding_limbs(spec):
    """The webbed limbs (wings, oars, fins) whose sway runs ALONG them, so the game shows them telescoping out of the body
    instead of beating. A body flat in the y-z plane, as `_kit.angles(2)` makes it, beats with "dir": [1, 0, 0]."""
    webbed = {m[side] for m in spec.get("membranes", []) for side in ("a", "b")}
    out = []
    for s in spec.get("spindles", []):
        w, path = s.get("sway") or {}, s.get("path")
        d = w.get("dir")
        if not path or s["name"] not in webbed or not isinstance(d, (list, tuple)) or w.get("amp", 0) < 2.0 or w.get("waves", 1.0) > 0.7:
            continue
        chord = [path[-1][c] - path[0][c] for c in range(3)]
        size = math.dist(path[-1], path[0]) * math.sqrt(sum(v * v for v in d))
        if size > 6.0 and abs(sum(a * b for a, b in zip(chord, d))) / size > 0.72:
            out.append(s["name"])
    return out


def limb_chains(spec):
    """How many limb chains the game's FaunaAttackDriver would find: the most child spindles any one spindle carries
    (build.py gives every spindle a Braid child, so every child spindle is a chain: a child with a child)."""
    count = {}
    for s in spec.get("spindles", []):
        if s.get("parent") is not None:
            count[s["parent"]] = count.get(s["parent"], 0) + 1
    return max(count.values()) if count else 0


# ------------------------------------------------------------------ loading and the self-test

def check_shipped(spec):
    """The laws a SHIPPED creature's transcription breaks (specs/shipped/): what can be read off a body that was not
    written in the generative language. A report for the redesign list, never a gate."""
    if not spec.get("shipped"):
        return check(spec)
    errs = []
    parts = list(spec["segments"].values()) if "segments" in spec else [spec]
    heart_r = HEART_WORLD / 2
    for part in parts:
        scale = part.get("root_scale", 1.0) or 1.0
        prisms = part["prisms"]
        if any(sk["mesh"] != "Assets/_Models/Fauna/bonita.fbx#BezierCurve.001" for sk in part["skin"]):
            errs.append("L2 the body wears a sculpted model (" + ", ".join(sorted({sk["mesh"].split("#")[1] for sk in part["skin"]}))
                        + "), not braid spindles from the Etherion")
        if part.get("heart"):
            h = part["heart"]["at"]
            ahead = [p["name"] for p in prisms if (p["at"][2] - h[2]) * scale > -heart_r]
            if ahead:
                errs.append(f"L1 {len(ahead)} prism(s) sit level with or ahead of the heart: {ahead[:4]}")
            # no up: every prism needs a partner a third of a turn (or less) round the travel axis
            for n in (3, 4, 5, 6):
                ang = 2 * math.pi / n
                if all(any(q["kind"] == p["kind"] and norm(sub(rot_z(sub(p["at"], h), ang), sub(q["at"], h))) <= 0.05 * max(1.0, norm(p["at"]))
                           for q in prisms) for p in prisms):
                    break
            else:
                errs.append("L6 the prisms repeat round the travel axis in no order from 3 to 6: the body has an up")
        if not prisms or any(p["kind"] not in PRISM_STATES for p in prisms):
            errs.append("L4 every prism on a lifeform is a health prism (health or danger state), and it has at least one")
        st = [p for p in prisms if p["kind"] == "danger" and max(p["size"]) >= STINGER_MIN_LENGTH / scale
              and max(p["size"]) >= STINGER_ASPECT * sorted(p["size"])[1]]
        if not st:
            errs.append("L5 no long skinny danger prism (a stinger)")
    errs.append("L6 steers with world up (SafeLookRotation's default), not a carried one" if spec.get("klass") != "BeeFauna" else "")
    return [e for e in errs if e]


def load(name):
    path = os.path.join(SPECS, name + ".py")
    sp = importlib.util.spec_from_file_location("fauna_spec_" + name, path)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod.SPEC


def self_test():
    import copy
    base = load("bee")
    fails = []
    if check(base):
        fails.append("the bee spec itself fails: " + "; ".join(check(base)))

    def planted(label, mutate, law):
        s = copy.deepcopy(base)
        mutate(s)
        got = check(s)
        if not any(e.startswith(law) for e in got):
            fails.append(f"planted '{label}' was not caught by {law} (got: {got[:2]})")

    def add_leg(s):
        s["prisms"].append({"name": "Strut", "spindle": s["spindles"][0]["name"], "kind": "health",
                            "at": [0.0, -1.8, -9.0], "size": [0.5, 2.0, 0.5], "axis": [0, 0, 1]})
    planted("a one-sided part (an up)", add_leg, "L6")
    planted("a stubby stinger", lambda s: [p.update(size=[1.5, 1.5, 3.0]) for p in s["prisms"] if p.get("role") == "stinger"], "L5")
    planted("no stinger", lambda s: s.update(prisms=[p for p in s["prisms"] if p.get("role") != "stinger"]), "L5")
    planted("a prism off its limb", lambda s: [p.update(spindle="Vane1") for p in s["prisms"] if p["name"] == "VanePlate0"], "L3")
    planted("the body ahead of the heart", lambda s: s["spindles"][0].update(to=[0.0, 0.0, 4.0]), "L1")
    planted("a solid model skin", lambda s: s.update(model="Bee.fbx"), "L2")
    planted("steering with world up", lambda s: s.update(steering_up="world"), "L6")
    planted("Space not eroded", lambda s: s["elements"]["Space"].update(erode_spindle=False), "L8")
    planted("a Time body that is not faster", lambda s: s["elements"]["Time"].update(speed_scale=1.0), "L8")
    planted("a Time body resized", lambda s: s["elements"]["Time"].update(body_scale=2.0), "L8")
    planted("a stinger that keeps its size on Space", lambda s: s["elements"]["Space"].update(stinger_thins=False), "L8")
    planted("a Mass heart inside its shields", lambda s: s["elements"]["Mass"].update(body_scale=2.5), "L8")
    planted("a Mass body shrunk under the base body", lambda s: (s["elements"]["Mass"].update(body_scale=0.6),
                                                                  s["elements"]["Space"].update(body_scale=0.6 * SPACE_OVER_MASS)), "L8")
    planted("a trail prism on the body", lambda s: s["prisms"][0].update(kind="trail"), "L4")
    planted("a leg by name", lambda s: s["spindles"][1].update(name="Leg1") or [p.update(spindle="Leg1") for p in s["prisms"] if p["spindle"] == base["spindles"][1]["name"]], "L9")

    def overlap(s):
        h = [p for p in s["prisms"] if p.get("kind") == "health"][0]
        s["prisms"].append(dict(h, name=h["name"] + "Twin", at=list(h["at"])))
    planted("two prisms in one place", overlap, "L7")
    planted("no possession block", lambda s: s.pop("possession"), "L11")
    planted("a lunge on a body the game will whip", lambda s: s["possession"].update(attack="lunge"), "L11")
    planted("a whip on a body with no limbs",
            lambda s: [sp.update(parent=None, **{"from": [0.0, 0.0, -1.5]}) for sp in s["spindles"] if sp["name"].startswith("Vane")], "L11")
    planted("a limb floating free", lambda s: s["spindles"][-1].update(**{"from": [0.0, 0.0, -40.0], "to": [0.0, 0.0, -42.0]}), "L2")
    return fails


def main(argv):
    if "--self-test" in argv:
        fails = self_test()
        for f in fails:
            print("FAIL:", f)
        print("celestial self-test:", "ok" if not fails else f"{len(fails)} problem(s)")
        return 1 if fails else 0
    if "--shipped" in argv:   # the redesign list: the laws each creature the game already ships breaks (a report)
        import recreate
        for key in recreate.dossier_keys():
            errs = check_shipped(recreate.load_spec(key))
            print(f"{key}: " + ("celestial" if not errs else f"{len(errs)} law(s) broken"))
            for e in errs:
                print("   ", e)
        return 0
    names = sorted(f[:-3] for f in os.listdir(SPECS) if f.endswith(".py") and not f.startswith("_")) if "--all" in argv \
        else [a for a in argv if not a.startswith("-")]
    if not names:
        print(__doc__)
        return 2
    bad = 0
    for name in names:
        errs = check(load(name))
        for e in errs:
            print(f"FAIL {name}: {e}")
        print(f"{name}: {'celestial' if not errs else str(len(errs)) + ' law(s) broken'}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
