#!/usr/bin/env python3
"""The colony kit: fauna of more than one crystal (Big, Giant, Kaiju) as colonies of one-crystal MEMBERS.

    python3 Tools/Build/fauna_kit/ladder/colony.py check-part <part>            # a member against the laws, with its allowances
    python3 Tools/Build/fauna_kit/ladder/colony.py sheet-part <part> <png>      # a member from the side, above and ahead
    python3 Tools/Build/fauna_kit/ladder/colony.py check <species>              # the colony bars, every crystal count
    python3 Tools/Build/fauna_kit/ladder/colony.py sheet <species> <c> <png> [t] # the whole colony at c crystals: side, above, ahead (t: moving, at t seconds)
    python3 Tools/Build/fauna_kit/ladder/colony.py export                       # /tmp/ladder/out/colony.json for the page
    python3 Tools/Build/fauna_kit/ladder/colony.py --all                        # every part and every species

Garrett, 2026-12-11: a crystal holds at most 20 prisms; Big fauna have 3 to 10 crystals, Giant 20 to 30, Kaiju 50 to
100 (a kaiju is longer than 3 cells); "groups of tadpoles could swarm as a whale and then transform into a whale. a
whale could have many crystals"; "as fauna loose prisms they loose crystals". The game already has one body built
this way, the worm colony (WormFauna: head, body and tail members, each with its own heart), so a fauna of many
crystals is a COLONY: each member is one crystal, at most 20 prisms and its own wire part, and the species is a
generator `layout(c)` that says where every member sits at EVERY crystal count c. A body that loses a crystal is the
same generator one count down, so there is a body for every prism count by construction.

A MEMBER PART (ladder/parts/<key>.py, `PART = member(...)`) is written in the fauna kit's own language (specs/_kit.py:
K.grown limbs, membranes, prisms; the crystal at the member's own origin, travelling +z, the same N times round its
axis). This file checks it with celestial.check, which it does NOT edit, and allows a member three things a whole
creature may not do, each printed when used:
  - no sting (a colony carries its stings on the members that end it),
  - fewer than three health prisms (one at least),
  - wire that leads its own crystal by up to half the member's length (a member trails its neighbour, not open water).
Every other law holds. A member's own caps: at most 20 prisms, at most 2,000 vertices at scale 1 (a kaiju draws 100
members), and every limb sways.

A SPECIES (ladder/colonies/<key>.py) has COLONY = {...} and layout(c) -> stations, each
{"id", "part", "role", "p": [x, y, z], "q": [x, y, z, w], "s": scale, "chain", "u"}: ids persist across counts, and
layout(c - 1) is layout(c) without exactly one id (the member that withers last-in-first-out), so a survivor is the
same member one count down. This file writes nothing but the pictures and the export it is asked for.
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "specs"))
sys.path.insert(0, os.path.join(HERE, "parts"))
import body as BODY  # noqa: E402
import celestial as C  # noqa: E402
import spindle as SP  # noqa: E402
import _kit as K  # noqa: E402

PARTS, COLONIES = os.path.join(HERE, "parts"), os.path.join(HERE, "colonies")
OUT = "/tmp/ladder/out/colony.json"
PER_CRYSTAL = 20            # Garrett: a crystal holds at most 20 prisms
CELL = 2400.0               # a cell is 2,400 u across (membraneRadius 1200 on every arcade controller)
KAIJU = 4.97                # WormColonyConfig's Kaiju scale: what the game already multiplies a colony member by
MEMBER_VERTS = 2000         # a member's mesh at scale 1: a kaiju draws 100 of them
MEMBER_LEAD = 0.5           # a member's wire may lead its crystal by this share of the member's whole length
STATION_MOVE = 1.5          # a survivor moves at most this many stations between c and c - 1
TIERS = {"Big": (3, 10, 1), "Giant": (20, 30, 10), "Kaiju": (50, 100, 30)}      # crystals lo, hi, and hurt down to
HEART_GAP = C.HEART_WORLD + C.HEART_CLEAR      # two crystals are never nearer than a heart and its clearance


# ------------------------------------------------------------------ a member part

def extent(spindles, prisms=()):
    """(front, back): how far a member reaches ahead of and behind its own crystal, at scale 1."""
    zs = [q[2] for s in spindles for q in C.polyline(s)] + [c[2] for p in prisms for c in C.box_corners(p)]
    return max(0.0, max(zs)), max(0.0, -min(zs))


def member(name, symmetry, spindles, prisms, membranes=(), premise="", feel="", role="omnivore", sway_hz=0.5, rear=None, nest=0.0):
    """A member part as a spec the fauna kit can build and check. Everything a whole creature states and a member has
    no say in (the element table, a rider's numbers, how far its wire leads) is filled in from the part itself.
    `rear`: how far behind its crystal the next member joins it (its trunk's end; default its whole reach, so a
    flipper or a fluke that sweeps further back does not push the next member away). `nest`: how far this member's
    front sits INSIDE the member ahead, so its staves start within that one's wall and the outline runs on."""
    front, back = extent(spindles, prisms)
    # `lead` is rounded UP: rounded to nearest, a limb whose foremost point comes from smoothing led its own stated
    # lead by 0.00001 and failed law L1 (the law is read as it stands; only what the member states changed).
    spec = {"species": name, "member": True, "premise": premise, "role": role, "symmetry": symmetry, "sway_hz": sway_hz,
            "steering_up": "carried", "mouth": "none", "spindles": list(spindles), "membranes": list(membranes),
            "prisms": list(prisms), "lead": math.ceil(front * 1e4 - 1e-9) / 1e4, "front": round(front, 4), "back": round(back, 4),
            "rear": round(back if rear is None else rear, 4), "nest": float(nest)}
    spec["elements"] = K.elements(prisms) if any(p["kind"] == "health" for p in prisms) else {}
    spec["possession"] = {"top_speed": 24.0, "mouth_reach": 30.0, "feel": feel,
                          "attack": "whip" if C.limb_chains(spec) >= 3 else "lunge"}
    return spec


_PARTS, _COLS, _BODIES = {}, {}, {}


def _module(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def part_keys():
    return sorted(f[:-3] for f in os.listdir(PARTS) if f.endswith(".py") and not f.startswith("_"))


def colony_keys():
    return sorted(f[:-3] for f in os.listdir(COLONIES) if f.endswith(".py") and not f.startswith("_"))


def load_part(key):
    if key not in _PARTS:
        _PARTS[key] = _module(os.path.join(PARTS, key + ".py"), "part_" + key).PART
    return _PARTS[key]


def load_colony(key):
    if key not in _COLS:
        _COLS[key] = _module(os.path.join(COLONIES, key + ".py"), "colony_" + key)
    return _COLS[key]


def built(key):
    if key not in _BODIES:
        _BODIES[key] = BODY.from_spec(load_part(key))
    return _BODIES[key]


ALLOWED = (("L4 ", "fewer than three health prisms (a member needs one)"),
           ("L5 no stinger", "no sting (the colony's ending members carry them)"),
           ("L1 lead ", f"wire leads its crystal by up to {MEMBER_LEAD:.0%} of the member's length"))


def check_part(key):
    """(what is broken, which allowances were used, numbers). celestial.check is run as it stands."""
    part = load_part(key)
    errs, used = [], []
    for e in C.check(part):
        hit = next((why for head, why in ALLOWED if e.startswith(head)), None)
        if hit is None:
            errs.append(e)
        elif hit not in used:
            used.append(hit)
    health = [p for p in part["prisms"] if p["kind"] == "health"]
    if not health:
        errs.append("M1 a member has no health prism: every crystal carries one prism at least")
    if len(part["prisms"]) > PER_CRYSTAL:
        errs.append(f"M2 {len(part['prisms'])} prisms: a crystal holds {PER_CRYSTAL} at most")
    whole = part["front"] + part["back"]
    if part["front"] > MEMBER_LEAD * whole + 1e-6:
        errs.append(f"M3 the wire leads the crystal by {part['front']:.1f} of {whole:.1f} u: a member leads by half its length at most")
    verts = sum(len(w["verts"]) for w in built(key)["wires"])
    if verts > MEMBER_VERTS:
        errs.append(f"M4 {verts} vertices: a member is {MEMBER_VERTS} at most (larger `step`, `section=2`, fewer barbs)")
    still = [s["name"] for s in part["spindles"] if not SP.resolve(s).get("sway")]
    if still:
        errs.append("M5 limbs with no sway (every limb moves): " + ", ".join(still))
    return errs, used, {"prisms": len(part["prisms"]), "health": len(health), "verts": verts,
                        "front": part["front"], "back": part["back"]}


def body_json(key):
    """A member in the page's BODY shape (the contract): limbs resolved as the kit builds them, prisms ranked
    outermost first (rank 0 dies first)."""
    part, made = load_part(key), built(key)
    limbs = []
    for s in part["spindles"]:
        r = SP.resolve(s)
        limbs.append({"name": r["name"], "parent": r.get("parent"), "to_limb": r.get("to_limb"),
                      "path": [[round(v, 4) for v in p] for p in r["path"]], "girth": list(r.get("girth", [0.5, 0.2])),
                      "strands": r.get("strands", 3), "twist": r.get("twist", 1.5), "ties": r.get("ties", 3),
                      "step": r.get("step", 0.9), "normal": r.get("normal", [0.0, 1.0, 0.0]), "barbs": r.get("barbs"),
                      "sway": r.get("sway"), "glow": r.get("glow"), "design": r.get("design"),
                      "wire": r.get("wire", [0.09, 0.04]), "section": r.get("section", 3)})
    order = sorted(range(len(made["prisms"])), key=lambda i: -C.norm(made["prisms"][i]["at"]))
    rank = {i: n for n, i in enumerate(order)}
    prisms = [{"name": p["name"], "kind": p["kind"], "role": p.get("role"), "limb": p["limb"], "at": p["at"], "q": p["q"],
               "size": p["size"], "rank": rank[i]} for i, p in enumerate(made["prisms"])]
    return {"name": part["species"], "key": key, "count": len(prisms), "symmetry": part["symmetry"],
            "sway_hz": part["sway_hz"], "kind": "grown", "member": True, "front": part["front"], "back": part["back"],
            "limbs": limbs, "membranes": [dict(m) for m in part.get("membranes", [])], "prisms": prisms, "motion": None}


# ------------------------------------------------------------------ stations

def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def quat_facing(fwd, side=(1.0, 0.0, 0.0)):
    """The turn that takes a member's own frame (travelling +z, its x to the side) to face `fwd`, x as near `side` as it goes."""
    f = _unit(fwd)
    ref = list(side) if abs(sum(f[i] * side[i] for i in range(3))) < 0.97 else [0.0, 1.0, 0.0]
    u = _unit(_cross(f, ref))            # the member's y
    r = _cross(u, f)                     # the member's x
    m = [[r[0], u[0], f[0]], [r[1], u[1], f[1]], [r[2], u[2], f[2]]]
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = [(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, 0.25 * s]
    elif m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
        q = [0.25 * s, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s, (m[2][1] - m[1][2]) / s]
    elif m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
        q = [(m[0][1] + m[1][0]) / s, 0.25 * s, (m[1][2] + m[2][1]) / s, (m[0][2] - m[2][0]) / s]
    else:
        s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
        q = [(m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, 0.25 * s, (m[1][0] - m[0][1]) / s]
    return [round(v, 5) for v in q]


def quat_matrix(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def chain(items, start=(0.0, 0.0, 0.0), back=(0.0, 0.0, -1.0), side=(1.0, 0.0, 0.0), lap=0.0, name="spine", first_at_start=True):
    """Members end to end along one line. items = [(id, part, role, scale)], head first; `back` is the way the chain
    trails. Each member's rear meets the next one's front, overlapped by `lap` (a share of the smaller of the two
    reaches), so neighbours interlock instead of leaving water between. `first_at_start`: the first CRYSTAL sits at
    `start`; otherwise the first member's FRONT does (a chain that hangs off another member)."""
    turn = back if callable(back) else (lambda i: back)      # a CURVED chain gives each member its own way: back(i)
    out, at = [], list(start)
    for i, (mid, part, role, s) in enumerate(items):
        p = load_part(part)
        d = _unit(turn(i))
        if i == 0:
            if not first_at_start:
                at = [at[c] + d[c] * (p["front"] - p["nest"]) * s for c in range(3)]
        else:
            pk, pp, pr, ps = items[i - 1]
            prev = load_part(pp)
            dp = _unit(turn(i - 1))
            a, b = prev["rear"] * ps, (p["front"] - p["nest"]) * s - lap * min(prev["rear"] * ps, p["front"] * s)
            at = [at[c] + dp[c] * a + d[c] * b for c in range(3)]
        out.append({"id": mid, "part": part, "role": role, "p": [round(v, 2) for v in at], "q": quat_facing([-c for c in d], side),
                    "s": round(s, 4), "chain": name, "u": 0.0})
    for i, st in enumerate(out):
        st["u"] = round(i / max(1, len(out) - 1), 4)
    return out


def tail_point(station):
    """Where a station's member ends (its rear), in the colony's frame."""
    p = load_part(station["part"])
    m = quat_matrix(station["q"])
    back = [-m[0][2], -m[1][2], -m[2][2]]
    return [station["p"][c] + back[c] * p["rear"] * station["s"] for c in range(3)]


def world_prisms(station):
    """A station's prisms as boxes in the colony's frame: (centre, axes rows, half sizes)."""
    m, s = quat_matrix(station["q"]), station["s"]
    out = []
    for src in load_part(station["part"])["prisms"]:
        ax, half = C.box_axes(src)
        c = [sum(m[i][j] * src["at"][j] for j in range(3)) * s + station["p"][i] for i in range(3)]
        axes = [[sum(m[i][j] * a[j] for j in range(3)) for i in range(3)] for a in ax]
        out.append((c, axes, [v * s for v in half]))
    return out


def _overlap(a, b):
    """Separating-axis test for two boxes (centre, axes, halves)."""
    (ca, Aa, ha), (cb, Ab, hb) = a, b
    t = [cb[i] - ca[i] for i in range(3)]
    axes = list(Aa) + list(Ab) + [_cross(x, y) for x in Aa for y in Ab]
    for L in axes:
        n = math.sqrt(sum(c * c for c in L))
        if n < 1e-9:
            continue
        L = [c / n for c in L]
        ra = sum(ha[i] * abs(sum(Aa[i][k] * L[k] for k in range(3))) for i in range(3))
        rb = sum(hb[i] * abs(sum(Ab[i][k] * L[k] for k in range(3))) for i in range(3))
        if abs(sum(t[k] * L[k] for k in range(3))) > ra + rb - 1e-6:
            return False
    return True


def stations(key, c):
    return load_colony(key).layout(c)


def length_of(key, c):
    """The colony's length along its longest side, u: from wire and prism extents of every member."""
    lo, hi = [1e18] * 3, [-1e18] * 3
    for st in stations(key, c):
        part = load_part(st["part"])
        m = quat_matrix(st["q"])
        reach = max(part["front"], part["back"], _radius(st["part"])) * st["s"]
        for z in (part["front"], -part["back"]):
            w = [st["p"][i] + m[i][2] * z * st["s"] for i in range(3)]
            for i in range(3):
                lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
        del reach
    return max(hi[i] - lo[i] for i in range(3))


_RAD = {}


def _radius(part_key):
    if part_key not in _RAD:
        made = built(part_key)
        _RAD[part_key] = max([C.norm(v) for w in made["wires"] for v in w["verts"]] + [1.0])
    return _RAD[part_key]


def _prism_radius(part_key):
    part = load_part(part_key)
    return max([C.norm(c) for p in part["prisms"] for c in C.box_corners(p)] + [0.0])


def check_colony(key, verbose=True):
    """The colony bars (CONTRACT.md): every count lays out; <= 20 prisms a member; members never overlap; a survivor
    moves <= 1.5 stations between c and c - 1; a kaiju is longer than 3 cells at its top."""
    col = load_colony(key)
    info = col.COLONY
    lo, hi = info["crystals"]
    errs, rows = [], {}
    want = lambda cond, msg: (None if cond else errs.append(msg))
    t = TIERS.get(info["tier"])
    want(t is not None and (lo, hi) == t[:2] and info.get("hurt_to") == t[2],
         f"C0 tier {info['tier']} is {t}: the species says crystals {(lo, hi)} hurt to {info.get('hurt_to')}")
    prev, worst_move, worst_at, overlaps, near = None, 0.0, None, 0, 0
    box_memo, hit_memo = {}, {}
    for c in range(1, hi + 1):
        try:
            sts = col.layout(c)
        except Exception as e:      # noqa: BLE001
            errs.append(f"C1 layout({c}) raised {type(e).__name__}: {e}")
            prev = None
            continue
        want(len(sts) == c, f"C1 layout({c}) has {len(sts)} members: one member a crystal")
        ids = [s["id"] for s in sts]
        want(len(set(ids)) == len(ids), f"C1 layout({c}) repeats an id")
        for s in sts:
            n = len(load_part(s["part"])["prisms"])
            want(n <= PER_CRYSTAL, f"C2 member {s['id']} ({s['part']}) has {n} prisms")
        # members never overlap: crystals a heart and its clearance apart, no prism through another member's prism or heart
        keys = [(s["id"], s["part"], tuple(s["p"]), tuple(s["q"]), s["s"]) for s in sts]
        for k, s in zip(keys, sts):
            if k not in box_memo:
                bx = world_prisms(s)
                box_memo[k] = (bx, [math.sqrt(sum(h * h for h in b[2])) for b in bx])
        boxes = [box_memo[k][0] for k in keys]
        reach = [box_memo[k][1] for k in keys]
        rad = [_prism_radius(s["part"]) * s["s"] for s in sts]
        for i in range(len(sts)):
            for j in range(i + 1, len(sts)):
                d = math.dist(sts[i]["p"], sts[j]["p"])
                if d < HEART_GAP * min(sts[i]["s"], sts[j]["s"]):
                    near += 1
                    errs.append(f"C3 at {c} crystals {sts[i]['id']} and {sts[j]['id']} have crystals {d:.1f} u apart (under a heart and its clearance)") if near <= 4 else None
                if d > rad[i] + rad[j]:
                    continue
                pair = (keys[i], keys[j])
                if pair not in hit_memo:      # a pair that has not moved since the last count is not tested again
                    hit_memo[pair] = any(math.dist(a[0], b[0]) <= ra + rb and _overlap(a, b)
                                         for a, ra in zip(boxes[i], reach[i]) for b, rb in zip(boxes[j], reach[j]))
                hit = hit_memo[pair]
                if hit:
                    overlaps += 1
                    if overlaps <= 6:
                        errs.append(f"C3 at {c} crystals a prism of {sts[i]['id']} ({sts[i]['part']}) is inside a prism of {sts[j]['id']} ({sts[j]['part']})")
        # one member withers per count, and the survivors stay near where they were
        if prev is not None:
            was = {s["id"]: s for s in prev}
            gone = [i for i in ids if i not in was]
            lost = [i for i in was if i not in ids]
            want(len(gone) == 1 and not lost, f"C4 layout({c}) is not layout({c - 1}) plus one member (new {gone[:3]}, lost {lost[:3]})")
            for s in sts:
                if s["id"] in was:
                    others = [math.dist(s["p"], o["p"]) for o in sts if o is not s]
                    step = min(others) if others else 1.0
                    mv = math.dist(s["p"], was[s["id"]]["p"]) / max(step, 1e-6)
                    if mv > worst_move:
                        worst_move, worst_at = mv, (c, s["id"])
        prev = sts
        if c in (lo, hi, info.get("hurt_to", 1) + 1) or c == 1:
            rows[c] = (sum(len(load_part(s["part"])["prisms"]) for s in sts), length_of(key, c))
    want(worst_move <= STATION_MOVE + 1e-6, f"C5 a survivor moves {worst_move:.2f} stations ({worst_at}): {STATION_MOVE} at most")
    top_prisms, top_len = rows.get(hi, (0, 0.0))
    want(top_prisms <= hi * PER_CRYSTAL, f"C2 {top_prisms} prisms at {hi} crystals")
    want(top_prisms > PER_CRYSTAL * t[2] if t else True, f"C6 at its top the body has {top_prisms} prisms, not more than the tier below's top")
    if info["tier"] == "Kaiju":
        want(top_len >= 3 * CELL, f"C7 the kaiju is {top_len:.0f} u at {hi} crystals: longer than 3 cells is {3 * CELL:.0f} u")
        want(1000 <= top_prisms <= 2000, f"C7 the kaiju has {top_prisms} prisms at its top: 1,000 to 2,000")
    stats = {"rows": rows, "worst_move": round(worst_move, 3), "worst_at": worst_at, "overlaps": overlaps, "near": near,
             "top_prisms": top_prisms, "top_length": round(top_len, 1), "cells": round(top_len / CELL, 2)}
    if verbose:
        print(f"== {info['name']} ({info['tier']}: {lo} to {hi} crystals, hurt down to {info.get('hurt_to')})")
        for c in sorted(rows):
            print(f"   {c:3d} crystals: {rows[c][0]:5d} prisms, {rows[c][1]:8.0f} u long ({rows[c][1] / CELL:.2f} cells)")
        print(f"   every count 1..{hi} lays out: {'yes' if not any(e.startswith('C1') for e in errs) else 'NO'}")
        print(f"   prism overlaps between members: {overlaps}; crystals too near: {near}")
        print(f"   a survivor's largest move between counts: {worst_move:.2f} stations at {worst_at} (bar {STATION_MOVE})")
        for e in errs[:12]:
            print("   FAIL", e)
        if len(errs) > 12:
            print(f"   ... and {len(errs) - 12} more")
        print("   RESULT:", "PASS" if not errs else f"FAIL ({len(errs)})")
    return errs, stats


# ------------------------------------------------------------------ motion

MOTION_FORMULA = ("Every station carries its own motion numbers, so one formula moves every colony. With f = motion.frequency_hz "
                  "and x = f * t - lag (in cycles): the member's crystal is at p + a * sin(2 pi x); it is tilted by "
                  "tilt * cos(2 pi y) radians about `hinge` (a unit axis in the colony's frame), where y = f * t - tilt_lag and "
                  "tilt_lag is the station's own (it is lag when the station names none, so the tilt leads the heave by a quarter "
                  "cycle; a limb that paddles in step with its ring says tilt_lag = lag + 0.25); and it is scaled ACROSS its own "
                  "axis (its x and y, not its z) by sq[0] - (sq[0] - sq[1]) * pulse(x), where pulse(x) rises 0 -> 1 as "
                  "smoothstep over the first `squeeze_share` of each cycle and falls back as smoothstep over the rest. "
                  "Last, if motion.roll_hz is not 0, the WHOLE colony turns as one rigid body about its travel axis (z, "
                  "through the colony's origin) by 2 pi * roll_hz * t radians: every station's place and facing alike.")


def pulse(x, share):
    x = x % 1.0
    k = x / share if x < share else 1.0 - (x - share) / (1.0 - share)
    return k * k * (3.0 - 2.0 * k)


def station_motion(key, c, sts=None):
    """{id: {"a": [x, y, z], "lag": cycles, "tilt": radians, "tilt_lag"?: cycles, "hinge": [x, y, z], "sq": [open, squeezed]}}
    for layout(c). tilt_lag is the tilt's own phase (cycles), lag when the colony gives none: before 2026-12-13 every
    station's tilt was tied to its heave, so a limb could not paddle out of step with the ring it hangs from."""
    col = load_colony(key)
    sts = sts if sts is not None else col.layout(c)
    given = col.motion(c, sts) if hasattr(col, "motion") else {}
    out = {}
    for st in sts:
        m = given.get(st["id"], {})
        out[st["id"]] = {"a": [round(v, 3) for v in m.get("a", (0.0, 0.0, 0.0))], "lag": round(m.get("lag", 0.0), 4),
                         "tilt": round(m.get("tilt", 0.0), 4), "hinge": [round(v, 4) for v in m.get("hinge", (1.0, 0.0, 0.0))],
                         "sq": [round(v, 4) for v in m.get("sq", (1.0, 1.0))]}
        if "tilt_lag" in m:                       # written only when the colony names it, so the pages' data stay as they were
            out[st["id"]]["tilt_lag"] = round(m["tilt_lag"], 4)
    return out


def _axis_quat(axis, ang):
    h = math.sin(ang / 2)
    return [axis[0] * h, axis[1] * h, axis[2] * h, math.cos(ang / 2)]


def _qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


def posed(key, c, t):
    """layout(c) at time t (seconds), by MOTION_FORMULA: the reference the page's motion is checked against."""
    col = load_colony(key)
    sts = col.layout(c)
    mo = station_motion(key, c, sts)
    f = col.COLONY["motion"].get("frequency_hz", 0.5)
    share = col.COLONY["motion"].get("squeeze_share", 0.33)
    out = []
    for st in sts:
        m = mo[st["id"]]
        x = f * t - m["lag"]
        w = math.sin(2 * math.pi * x)
        st = dict(st, p=[st["p"][i] + m["a"][i] * w for i in range(3)])
        if m["tilt"]:
            st["q"] = _qmul(_axis_quat(m["hinge"], m["tilt"] * math.cos(2 * math.pi * (f * t - m.get("tilt_lag", m["lag"])))), st["q"])
        st["across"] = m["sq"][0] - (m["sq"][0] - m["sq"][1]) * pulse(x, share)
        out.append(st)
    roll = float(col.COLONY["motion"].get("roll_hz", 0.0))
    if roll:                                      # the whole colony rolls about its travel axis (Volvox, "the roller")
        ang = 2 * math.pi * roll * t
        ca, sa, qz = math.cos(ang), math.sin(ang), _axis_quat((0.0, 0.0, 1.0), ang)
        for st in out:
            x, y, z = st["p"]
            st["p"] = [x * ca - y * sa, x * sa + y * ca, z]
            st["q"] = _qmul(qz, st["q"])
    return out


# ------------------------------------------------------------------ pictures

def _gather(sts):
    segs, boxes, hearts = [], [], []
    for st in sts:
        made = built(st["part"])
        m, s, p, k = quat_matrix(st["q"]), st["s"], st["p"], st.get("across", 1.0)
        tr = lambda v, m=m, s=s, p=p, k=k: [(m[i][0] * v[0] * k + m[i][1] * v[1] * k + m[i][2] * v[2]) * s + p[i] for i in range(3)]
        for w in made["wires"]:
            vs = [tr(v) for v in w["verts"]]
            for a, b in w.get("edges", []):
                segs.append((vs[a], vs[b], bool(w.get("membrane"))))
        for pr in load_part(st["part"])["prisms"]:
            boxes.append(([tr(cn) for cn in C.box_corners(pr)], pr["kind"]))
        hearts.append(p)
    return segs, boxes, hearts


def _panel(g, origin, size, segs, boxes, hearts, hx, vx, title, flip=True):
    """One view: axis hx across (travel to the left when it is z and flip), axis vx up."""
    W, H = size
    allp = [q for a, b, _ in segs for q in (a, b)] + hearts + [c for cs, _ in boxes for c in cs]
    lo = [min(q[i] for q in allp) for i in range(3)]
    hi = [max(q[i] for q in allp) for i in range(3)]
    sc = 0.92 / max((hi[hx] - lo[hx]) / W, (hi[vx] - lo[vx]) / H, 1e-9)
    ch, cv = (hi[hx] + lo[hx]) / 2, (hi[vx] + lo[vx]) / 2
    sign = -1.0 if flip else 1.0
    px = lambda q: (origin[0] + W / 2 + sign * (q[hx] - ch) * sc, origin[1] + H / 2 - (q[vx] - cv) * sc)
    for a, b, mem in segs:
        g.line([px(a), px(b)], fill=(40, 90, 120) if mem else (110, 215, 255), width=1)
    for cs, kind in boxes:
        col_ = (255, 90, 120) if kind == "danger" else (255, 214, 120)
        for i, j in ((0, 1), (0, 2), (1, 3), (2, 3), (4, 5), (4, 6), (5, 7), (6, 7), (0, 4), (1, 5), (2, 6), (3, 7)):
            g.line([px(cs[i]), px(cs[j])], fill=col_, width=1)
    for h in hearts:
        x, y = px(h)
        r = max(2.0, C.HEART_WORLD / 2 * sc)
        g.ellipse([x - r, y - r, x + r, y + r], fill=(215, 170, 255))
    g.text((origin[0] + 10, origin[1] + 8), title, fill=(200, 210, 230))


def sheet_part(key, out, size=620):
    from PIL import Image, ImageDraw
    part = load_part(key)
    segs, boxes, hearts = _gather([{"part": key, "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "s": 1.0}])
    img = Image.new("RGB", (size * 3, size), (8, 12, 24))
    g = ImageDraw.Draw(img)
    _panel(g, (0, 0), (size, size), segs, boxes, hearts, 2, 1, f"{part['species']}: from the side (travels left)")
    _panel(g, (size, 0), (size, size), segs, boxes, hearts, 2, 0, "from above")
    _panel(g, (size * 2, 0), (size, size), segs, boxes, hearts, 0, 1, "from ahead", flip=False)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    return out


def sheet_colony(key, c, out, size=(1500, 520), t=None):
    """The colony at c crystals, from the side, from above and from ahead; with `t` (seconds) it is drawn MOVING, as
    the motion numbers pose it."""
    from PIL import Image, ImageDraw
    col = load_colony(key)
    sts = col.layout(c) if t is None else posed(key, c, t)
    segs, boxes, hearts = _gather(sts)
    W, H = size
    img = Image.new("RGB", (W, H * 3), (8, 12, 24))
    g = ImageDraw.Draw(img)
    _panel(g, (0, 0), (W, H), segs, boxes, hearts, 2, 1, "from the side")
    _panel(g, (0, H), (W, H), segs, boxes, hearts, 2, 0, "from above")
    _panel(g, (0, H * 2), (W, H - 22), segs, boxes, hearts, 0, 1, "from ahead (it travels toward you)", flip=False)
    L = length_of(key, c)
    n = sum(len(load_part(s["part"])["prisms"]) for s in sts)
    g.text((10, H * 3 - 18), f"{col.COLONY['name']} at {c} crystals: {n} prisms, {L:.0f} u long ({L / CELL:.2f} cells of {CELL:.0f} u). It travels to the left.",
           fill=(200, 210, 230))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    return out


# ------------------------------------------------------------------ export

def export(path=OUT):
    species, used_parts = {}, set()
    for key in colony_keys():
        col = load_colony(key)
        info = col.COLONY
        lo, hi = info["crystals"]
        born = {}
        layouts = {}
        for c in range(1, hi + 1):
            sts = col.layout(c)
            for s in sts:
                born.setdefault(s["id"], c)
            layouts[c] = sts
        out_l = {}
        for c, sts in layouts.items():
            rows = []
            mo = station_motion(key, c, sts)
            for s in sts:
                used_parts.add((key, s["part"]))
                rows.append({"id": s["id"], "part": s["part"], "role": s["role"], "p": s["p"], "q": s["q"], "s": s["s"],
                             "chain": s.get("chain", "spine"), "u": s.get("u", 0.0), "wither": c - born[s["id"]], **mo[s["id"]]})
            out_l[str(c)] = rows
        L = length_of(key, hi)
        species[key] = {"name": info["name"], "key": key, "tier": info["tier"], "crystals": [lo, hi],
                        "hurt_to": info["hurt_to"], "symmetry": info.get("symmetry", 2), "premise": info["premise"],
                        "science": info["science"], "becomes": info.get("becomes"),
                        "parts": {p: body_json(p) for k, p in sorted(used_parts) if k == key},
                        "layouts": out_l, "span": {"c": hi, "length_u": round(L, 1), "cells": round(L / CELL, 2)},
                        "motion": dict({"roll_hz": 0.0}, **dict(info["motion"], stations=MOTION_FORMULA))}
    order = sorted(species, key=lambda k: -species[k]["crystals"][1])
    data = {"per_crystal": PER_CRYSTAL, "cell": CELL, "species": species, "chain": order,
            "note": "A member with k prisms left shows its prisms of rank >= full - k (rank 0 dies first). In a colony "
                    "the member with the lowest `wither` loses its prisms first; when it has none it dies, and the body "
                    "is the layout one count down (the same ids, less that one)."}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    return path, {k: (len(v["parts"]), v["span"]) for k, v in species.items()}


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    if argv[0] == "check-part" and len(argv) >= 2:
        errs, used, n = check_part(argv[1])
        print(f"== {argv[1]}: {n['prisms']} prisms ({n['health']} health), {n['verts']} vertices (bar {MEMBER_VERTS}), "
              f"reaches {n['front']:.1f} ahead and {n['back']:.1f} behind its crystal")
        for u in used:
            print("   allowed for a member:", u)
        for e in errs[:12]:
            print("   FAIL", e)
        if len(errs) > 12:
            print(f"   ... and {len(errs) - 12} more")
        print("   RESULT:", "PASS" if not errs else f"FAIL ({len(errs)})")
        return 1 if errs else 0
    if argv[0] == "sheet-part" and len(argv) >= 3:
        print("sheet:", sheet_part(argv[1], argv[2]))
        return 0
    if argv[0] == "check" and len(argv) >= 2:
        return 1 if check_colony(argv[1])[0] else 0
    if argv[0] == "sheet" and len(argv) >= 4:
        print("sheet:", sheet_colony(argv[1], int(argv[2]), argv[3], t=float(argv[4]) if len(argv) > 4 else None))
        return 0
    if argv[0] == "export":
        path, n = export(argv[1] if len(argv) > 1 else OUT)
        print("export:", path, os.path.getsize(path), "bytes", n)
        return 0
    if argv[0] == "--all":
        bad = 0
        for k in part_keys():
            errs, used, n = check_part(k)
            print(f"part {k:16s} {n['prisms']:2d} prisms {n['verts']:5d} verts  {'PASS' if not errs else 'FAIL: ' + errs[0]}")
            bad += bool(errs)
        for k in colony_keys():
            bad += bool(check_colony(k)[0])
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
