#!/usr/bin/env python3
"""
The BREATHING CRYSTAL's bake (Docs/ECOSYSTEM.md 37.15): the whole life of one quasicrystal,
worked out once as a list of timed events, so the game plays it back with a cursor and never
does lattice arithmetic at run time.

THE CRYSTAL
-----------
The lattice is the species' own (QuasicrystalLatticeData: a cut through a six-dimensional
cubic lattice, accepted where the perpendicular image falls inside a rhombic-triacontahedron
window). Here the window is CENTRED on the founder, so the crystal at rest has full
icosahedral symmetry about it. The window then slides out and back along a five-fold axis,
then a three-fold, then a two-fold, passing through the centre between each. On each axis the
lattice keeps that axis's symmetry, so the struts that must change place do so in fives, then
threes, then twos.

WHAT A STRUT DOES
-----------------
A strut whose place leaves the window is paired with a nearby place that has just entered it
and GLIDES there, without turning where it can. A strut with nowhere near to go is drawn back
into the heart that owns its place, and a place with no strut near is filled from its heart:
the hearts are the reservoir. Every pairing is made a whole symmetric set at a time.

WHAT STATE A STRUT WEARS
------------------------
The struts are the edges of polyhedral cages, and each ELEMENT answers to one kind of cage
(Garrett, 2026-12-12): MASS to the thin rhombohedron (12 edges), CHARGE to the rhombic
icosahedron (40), SPACE to the rhombic dodecahedron (24), TIME to the rhombic triacontahedron
(60). A strut that is an edge of a COMPLETE cage of its element's kind is CAGED; the rest are
bare. What a caged strut wears is the game's choice (Mass and Space shield, Charge and Time
make danger: BreathingCrystalConfigSO). As struts move, cages break and others complete, so
struts keep passing between bare and caged. A strut takes its new state when it arrives.

The struts move the same way for every element; only the changes of state differ. So there
is one table per element, each baked with bake(dict(family=...)).

THE OUTPUT
----------
bake(params) returns plain data in lattice units (one edge = 1, the founder at the origin):
places (midpoint, axis, owning heart), hearts, the growth events and the loop events. The
loop ends exactly where it began, so it repeats for good. Events are per strut, in time order,
a symmetric set's members contiguous.

Everything that decides an ORDER is computed with +, -, *, / and sqrt only and compared after
rounding, so the bake is the same on every machine (no libm call feeds a comparison).

This file is a library and a READER: `python3 Tools/Build/breathing_crystal_bake.py` prints
the bake's numbers and verifies them; it writes nothing. The writer is
author_breathing_crystal_assets.py.
"""

import itertools
import math
import struct
import sys

# ── The lattice (QuasicrystalLatticeData.cs; the constants are that file's) ──
PAR = [
    (0.0, 0.0, 1.0),
    (0.894427190999916, 0.0, 0.447213595499958),
    (0.276393202250021, 0.850650808352040, 0.447213595499958),
    (-0.723606797749979, 0.525731112119134, 0.447213595499958),
    (-0.723606797749979, -0.525731112119133, 0.447213595499958),
    (0.276393202250021, -0.850650808352040, 0.447213595499958)]
PERP = [
    (0.0, 0.0, 1.0),
    (0.894427190999916, 0.0, -0.447213595499958),
    (-0.723606797749979, 0.525731112119134, -0.447213595499958),
    (0.276393202250021, -0.850650808352040, -0.447213595499958),
    (0.276393202250021, 0.850650808352040, -0.447213595499958),
    (-0.723606797749979, -0.525731112119133, -0.447213595499958)]
FACES = [
    (0.0, 1.0, 0.0), (0.587785252292473, 0.809016994374947, 0.0), (0.951056516295154, 0.309016994374947, 0.0),
    (0.951056516295154, -0.309016994374948, 0.0), (0.587785252292473, -0.809016994374948, 0.0),
    (0.262865556059567, 0.809016994374947, 0.525731112119134), (0.425325404176020, -0.309016994374947, 0.850650808352040),
    (0.425325404176020, 0.309016994374947, 0.850650808352040), (0.262865556059567, -0.809016994374948, 0.525731112119133),
    (0.688190960235587, 0.5, -0.525731112119134), (0.162459848116453, -0.5, -0.850650808352040),
    (0.525731112119134, 0.0, -0.850650808352040), (0.850650808352040, 0.0, 0.525731112119134),
    (0.162459848116453, 0.5, -0.850650808352040), (0.688190960235586, -0.5, -0.525731112119134)]
SUPPORT = 1.376381920471174

# A vertex is six small integers packed into one (6 bits each, biased), so dicts can key on it.
POW = [1, 64, 4096, 262144, 16777216, 1073741824]
BIAS = 32
ZERO = sum(BIAS * p for p in POW)

NORMAL, SHIELD, DANGER = 0, 1, 2
APPEAR, RISE, SINK, MOVE, STATE = 0, 1, 2, 3, 4
KIND_NAMES = ("appear", "rise", "sink", "move", "state")

DEFAULTS = dict(
    amp=0.45,           # how far the window slides along each axis (perp units), less where the founder's star would break
    flux=85.0,          # struts that set off per second, at pace 1
    move_time=0.55,     # seconds a strut takes to glide to its new place
    blend_time=0.45,    # seconds a strut takes to change state once it has arrived
    rest=0.25,          # seconds of stillness at the far end of an axis and at the centre
    heart_radius=4.6,   # hearts this close to the founder join the crystal (edge lengths)
    colony_radius=5.3,  # struts this close to the founder are grown
    heartbeat=2.0,      # seconds between shells of hearts being born
    wave_speed=0.4,     # edge lengths a heart's reach widens per second
    born=0.45,          # seconds a new strut takes to finish forming
    grow_flux=300.0,    # struts that form per second while the crystal grows, at pace 1
    pair_reach=2.6,     # a leaving strut is paired with an arriving one no farther than this (edge lengths)
    turning=False,      # may a strut turn as it glides? off: one that would is drawn into its heart instead
    family="triacontahedron",   # the kind of cage whose complete edges are caged: a key of FAMILIES
)


def comp(k, i):
    return (k // POW[i]) % 64 - BIAS


def step(k, axis, sign):
    return k + sign * POW[axis]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(v):
    n = math.sqrt(dot(v, v))
    return (v[0] / n, v[1] / n, v[2] / n)


def project(n, basis):
    return tuple(sum(n[i] * basis[i][c] for i in range(6)) for c in range(3))


def window_margin(x, y, z):
    far = 0.0
    for f in FACES:
        d = abs(x * f[0] + y * f[1] + z * f[2])
        if d > far:
            far = d
    return SUPPORT - far


def q(d):
    """A length, rounded so that equal lengths compare equal on every machine."""
    return int(round(d * 1e7))


# ── The cages ───────────────────────────────────────────────────────────────

def zonohedron(axes):
    """Hull edges of the zonohedron spanned by a set of axes, as (corner offset, axis) from its base corner."""
    edges = {}
    for xi in range(len(axes)):
        for yi in range(xi + 1, len(axes)):
            for sign in (-1, 1):
                i, j = axes[xi], axes[yi]
                n = cross(PAR[i], PAR[j])
                base = 0
                for k in axes:
                    if k != i and k != j and sign * dot(PAR[k], n) > 0:
                        base += POW[k]
                for o, a in ((base, i), (base, j), (base + POW[j], i), (base + POW[i], j)):
                    edges[o * 6 + a] = (o, a)
    return list(edges.values())


def _volume(triple):
    a, b, c = (PAR[i] for i in triple)
    return abs(dot(a, cross(b, c)))


# Each kind of cage is the zonohedron spanned by some of the six strut directions, in every
# orientation the lattice allows. Three directions span a rhombohedron: ten of the twenty are
# thick and ten thin, told apart by volume.
_TRIPLES = list(itertools.combinations(range(6), 3))
_THIN_BELOW = (min(map(_volume, _TRIPLES)) + max(map(_volume, _TRIPLES))) / 2
FAMILY_AXES = dict(
    thin=[t for t in _TRIPLES if _volume(t) < _THIN_BELOW],     # 12 edges, ten orientations
    icosahedron=list(itertools.combinations(range(6), 5)),      # 40 edges, six orientations
    dodecahedron=list(itertools.combinations(range(6), 4)),     # 24 edges, fifteen orientations
    triacontahedron=[tuple(range(6))],                          # 60 edges, one orientation
)
FAMILIES = {name: [zonohedron(list(axes)) for axes in sets] for name, sets in FAMILY_AXES.items()}
# The table carries the family's code, so the game can tell which cage a file was baked for.
FAMILY_CODE = dict(thin=0, icosahedron=1, dodecahedron=2, triacontahedron=3)
FAMILY_NAMES = dict(thin="thin rhombohedra", icosahedron="icosahedra", dodecahedron="dodecahedra",
                    triacontahedron="triacontahedra")
# The cage each element answers to (Garrett, 2026-12-12). The state a caged strut wears is not
# baked: BreathingCrystalConfigSO names it (Mass and Space shield, Charge and Time make danger).
ELEMENT_FAMILY = dict(Mass="thin", Charge="icosahedron", Space="dodecahedron", Time="triacontahedron")
CAGED = 1


# ── The symmetries ──────────────────────────────────────────────────────────

def lattice_map(turn):
    """A symmetry of the crystal, as what it does to the six lattice axes: image[i] = (axis, sign)."""
    image = []
    for a in PAR:
        v = turn(a)
        j = next(n for n, b in enumerate(PAR) if abs(dot(v, b)) > 0.999)
        image.append((j, 1 if dot(v, PAR[j]) > 0 else -1))
    return image


def map_edge(ek, image):
    """An edge (lower corner * 6 + axis) carried by a symmetry about the founder."""
    axis, mk = ek % 6, ek // 6
    k = ZERO
    for i in range(6):
        k += comp(mk, i) * image[i][1] * POW[image[i][0]]
    j, sign = image[axis]
    return (k if sign > 0 else k - POW[j]) * 6 + j


def orbit_of(ek, image):
    """Everything a symmetry carries an edge onto, starting with the edge itself."""
    out = [ek]
    if image is not None:
        n = map_edge(ek, image)
        while n != ek:
            out.append(n)
            n = map_edge(n, image)
    return out


def build_syms():
    """The three axes the window slides along, all in one mirror plane of the crystal, and that mirror."""
    signs = (1, -1)
    five = (1, 0, 0, 0, 0, 0)
    # A three-fold axis is the sum of three lattice axes at equal angles; take the one nearest the five-fold in the window.
    three, best = None, -2.0
    for i in range(6):
        for j in range(i + 1, 6):
            for k in range(j + 1, 6):
                for sj in signs:
                    for sk in signs:
                        n = [0] * 6
                        n[i], n[j], n[k] = 1, sj, sk
                        p = project(n, PERP)
                        if abs(dot(p, p) - 5.683) > 0.01:
                            continue
                        for flip in signs:
                            d = dot(unit(p), PERP[0]) * flip
                            if d > best + 1e-9:
                                best, three = d, tuple(x * flip for x in n)
    # A two-fold axis is the sum of two; take the nearest one that lies in the plane of the other two.
    two, best = None, -2.0
    d3 = unit(project(three, PERP))
    normal = unit(cross(PERP[0], d3))
    for i in range(6):
        for j in range(i + 1, 6):
            for sj in signs:
                n = [0] * 6
                n[i], n[j] = 1, sj
                p = project(n, PERP)
                if abs(dot(p, p) - 2.894) > 0.01 or abs(dot(unit(p), normal)) > 1e-6:
                    continue
                for flip in signs:
                    u = tuple(x * flip for x in unit(p))
                    d = dot(u, PERP[0]) + dot(u, d3)
                    if d > best + 1e-9:
                        best, two = d, tuple(x * flip for x in n)
    rays = []
    for name, fold, n in (("five-fold", 5, five), ("three-fold", 3, three), ("two-fold", 2, two)):
        par = unit(project(n, PAR))
        angle = 2 * math.pi / fold
        c, s = math.cos(angle), math.sin(angle)

        def turned(a, par=par, c=c, s=s):
            d, x = dot(a, par), cross(par, a)
            return tuple(a[i] * c + x[i] * s + par[i] * d * (1 - c) for i in range(3))
        rays.append(dict(name=name, fold=fold, n=n, perp=unit(project(n, PERP)), par=par, image=lattice_map(turned)))
    m = unit(cross(rays[0]["par"], rays[1]["par"]))

    def flip_in(a):
        d = 2 * dot(a, m)
        return tuple(a[i] - d * m[i] for i in range(3))
    rays.append(dict(name="mirror", fold=2, par=m, image=lattice_map(flip_in)))
    return rays


SYMS = build_syms()
RAYS = SYMS[:3]
MIRROR = 3


def span(perp_point, d):
    """For which window positions s along a ray a lattice point is inside the window: lo < s < hi."""
    lo, hi = -1e9, 1e9
    for f in FACES:
        c = dot(f, d)
        qv = dot(f, perp_point)
        if abs(c) < 1e-12:
            if abs(qv) >= SUPPORT - 1e-9:
                return (1.0, -1.0)
            continue
        a, b = (qv - SUPPORT) / c, (qv + SUPPORT) / c
        if a > b:
            a, b = b, a
        if a > lo:
            lo = a
        if b < hi:
            hi = b
    return (lo, hi)


# ── The bake ────────────────────────────────────────────────────────────────

class Point:
    __slots__ = ("k", "perp", "par", "r", "m", "span")


class Edge:
    __slots__ = ("ek", "mk", "axis", "mid", "r", "spans", "h", "hd")


class Rec:
    __slots__ = ("ek", "mk", "axis", "caged", "shown", "worn", "due")


def bake(params=None):
    B = dict(DEFAULTS)
    if params:
        B.update(params)
    S0 = 1e-7
    reach = B["colony_radius"]
    cache = {}
    checks = []

    def at(k):
        v = cache.get(k)
        if v is not None:
            return v
        x = y = z = ax = ay = az = 0.0
        for i in range(6):
            n = comp(k, i)
            x += n * PERP[i][0]; y += n * PERP[i][1]; z += n * PERP[i][2]
            ax += n * PAR[i][0]; ay += n * PAR[i][1]; az += n * PAR[i][2]
        v = Point()
        v.k, v.perp, v.par = k, (x, y, z), (ax, ay, az)
        v.r = math.sqrt(ax * ax + ay * ay + az * az)
        v.m = window_margin(x, y, z)
        v.span = [span(v.perp, ray["perp"]) for ray in RAYS]
        cache[k] = v
        return v

    def rest(k):
        return at(k).m > 1e-7

    def twelve(k):
        if not rest(k):
            return False
        return all(rest(step(k, a, 1)) and rest(step(k, a, -1)) for a in range(6))

    def heart(k):
        """Twelve struts meet there and no neighbour sits deeper in the window (a tie goes to the one nearer the founder)."""
        if not twelve(k):
            return False
        v = at(k)
        for a in range(6):
            for s in (-1, 1):
                u = step(k, a, s)
                if not twelve(u):
                    continue
                w = at(u)
                if w.m > v.m + 1e-7 or (abs(w.m - v.m) <= 1e-7 and w.r < v.r - 1e-7):
                    return False
        return True

    # How far the window may slide on each axis before the founder would lose one of its twelve struts.
    amps = []
    for i in range(3):
        limit = min(at(step(ZERO, a, s)).span[i][1] for a in range(6) for s in (-1, 1))
        amps.append(min(B["amp"], 0.9 * limit))

    # Every lattice point the window can hold somewhere on the loop, a little past the crystal's rim.
    points, queue, hearts = {ZERO}, [ZERO], []
    while queue:
        k = queue.pop()
        if at(k).r <= B["heart_radius"] and heart(k):
            hearts.append(at(k))
        for a in range(6):
            for s in (-1, 1):
                u = step(k, a, s)
                w = at(u)
                if u in points or w.r > reach + 0.6 or w.m <= -B["amp"]:
                    continue
                points.add(u)
                queue.append(u)
    hearts.sort(key=lambda h: (q(h.r), h.k))
    # Hearts are born a whole shell at a time: every heart at one distance from the founder together.
    heart_born, shell, last = [], -1, None
    for h in hearts:
        if last is None or q(h.r) - last > 1000:
            shell += 1
            last = q(h.r)
        heart_born.append(shell * B["heartbeat"])

    # Every edge the loop can ever hold, with the stretch of each axis it stands on.
    edges = {}
    for k in sorted(points):
        for axis in range(6):
            u = step(k, axis, 1)
            if u not in points:
                continue
            a, b, d = at(k), at(u), PAR[axis]
            mid = (a.par[0] + d[0] / 2, a.par[1] + d[1] / 2, a.par[2] + d[2] / 2)
            r = math.sqrt(dot(mid, mid))
            if r > reach:
                continue
            spans = []
            for i in range(3):
                lo, hi = max(a.span[i][0], b.span[i][0]), min(a.span[i][1], b.span[i][1])
                # An edge that would stand for less than a hair's width of travel is left out: it would arrive and leave at once.
                spans.append((1.0, -1.0) if hi - lo < 1e-5 else (lo, hi))
            # Each place belongs to the heart nearest its middle: that heart lays it, and lends or takes back its strut.
            best_h, best_d = 0, None
            for n, p in enumerate(hearts):
                dd = q(math.sqrt((mid[0] - p.par[0]) ** 2 + (mid[1] - p.par[1]) ** 2 + (mid[2] - p.par[2]) ** 2))
                if best_d is None or dd < best_d:
                    best_h, best_d = n, dd
            e = Edge()
            e.ek, e.mk, e.axis, e.mid, e.r, e.spans, e.h, e.hd = k * 6 + axis, k, axis, mid, r, spans, best_h, best_d / 1e7
            edges[e.ek] = e

    def stands(e, ray, s):
        return e.spans[ray][0] < s < e.spans[ray][1]

    def lead(ek, sym):
        return min(orbit_of(ek, SYMS[sym]["image"])) if sym >= 0 else ek

    # ── The logical crystal the events are worked out on ──
    kinds = FAMILIES[B["family"]]
    by_axis = [[(kind, o) for kind, hull in enumerate(kinds) for o, a in hull if a == axis] for axis in range(6)]
    laid, cage_count, cages, busy, events = {}, {}, [0], {}, []
    cage_log = []

    def state_of(rec):
        return CAGED if rec.caged > 0 else NORMAL

    def cage_edge(rec, delta, touched):
        """A strut stood up or came down: every cage that could hold it gains or loses an edge."""
        for kind, o in by_axis[rec.axis]:
            base = rec.mk - o
            key = base * len(kinds) + kind
            full = len(kinds[kind])
            had = cage_count.get(key, 0)
            has = had + delta
            if has:
                cage_count[key] = has
            else:
                del cage_count[key]
            completed, broken = has == full, had == full
            if not completed and not broken:
                continue
            cages[0] += 1 if completed else -1
            for eo, ea in kinds[kind]:
                e = laid.get((base + eo) * 6 + ea)
                if e is None:
                    continue
                e.caged += 1 if completed else -1
                touched[e.ek] = e

    def group(t, sym, moves, appears, sinks, travel, how):
        """Symmetric sets of struts changing place together. moves is a list of sets of (from, to);
        appears and sinks are lists of sets of edges. Events are logged per strut at t; what the change
        does to the cages is logged on arrival."""
        touched, carried = {}, []

        def leave(ek):
            rec = laid.pop(ek)
            cage_edge(rec, -1, touched)
            # A strut that sets off before a change of state has reached it never shows that change:
            # it carries what it WEARS at this moment, not what it was about to wear.
            for entry in rec.due:
                if entry["t"] > t:
                    entry["dead"] = True
                else:
                    rec.worn = entry["b"]
            return rec.worn

        def arrive(ek, shown):
            e = edges[ek]
            rec = Rec()
            rec.ek, rec.mk, rec.axis, rec.caged, rec.shown, rec.worn, rec.due = ek, e.mk, e.axis, 0, shown, shown, []
            laid[ek] = rec
            cage_edge(rec, 1, touched)
            touched[ek] = rec
            busy[ek] = t + travel

        for st in moves:
            for frm, _ in st:
                carried.append(leave(frm))
        for st in sinks:
            for ek in st:
                leave(ek)
                events.append(dict(t=t, kind=SINK, a=ek, b=edges[ek].h, sym=sym))
        n = 0
        for st in moves:
            for frm, to in st:
                arrive(to, carried[n])
                n += 1
                events.append(dict(t=t, kind=MOVE, a=frm, b=to, sym=sym))
        for st in appears:
            for ek in st:
                arrive(ek, NORMAL)
                events.append(dict(t=t, kind=how, a=ek, b=edges[ek].h, sym=sym))
        for ek in sorted(touched, key=lambda k: (lead(k, sym), k)):
            rec = touched[ek]
            if laid.get(ek) is not rec:
                continue
            now = state_of(rec)
            # rec.shown is what the strut will wear once every entry already written has played; a new
            # entry is written only when the cages now ask for something else.
            if now != rec.shown:
                entry = dict(t=t + travel, kind=STATE, a=ek, b=now, sym=sym)
                events.append(entry)
                keep = []
                for x in rec.due:
                    if x["t"] > t:
                        keep.append(x)
                    else:
                        rec.worn = x["b"]
                rec.due = keep + [entry]
            rec.shown = now
        cage_log.append((t + travel, cages[0]))

    def sets(leaving, arriving, sym):
        """Pair each leaving strut with a nearby place that has just opened, a whole symmetric set at a
        time. Returns the sets, innermost first: {'moves': [(from, to)..]} | {'sink': [..]} | {'rise': [..]}."""
        L = {e.ek: e for e in leaving}
        A = {e.ek: e for e in arriving}
        image = SYMS[sym]["image"]
        out = []
        for turning in ((False, True) if B["turning"] else (False,)):
            options = []
            for l in L.values():
                for a in A.values():
                    if not turning and l.axis != a.axis:
                        continue
                    d = q(math.sqrt((l.mid[0] - a.mid[0]) ** 2 + (l.mid[1] - a.mid[1]) ** 2 + (l.mid[2] - a.mid[2]) ** 2))
                    if d <= q(B["pair_reach"]):
                        options.append((d, l.ek, a.ek))
            options.sort()
            for _, lk, ak in options:
                if lk not in L or ak not in A:
                    continue
                frm, to = orbit_of(lk, image), orbit_of(ak, image)
                if len(frm) != len(to) or not all(k in L for k in frm) or not all(k in A for k in to):
                    continue
                out.append(dict(r=q(L[lk].r), key=lk, sym=sym, moves=list(zip(frm, to))))
                for k in frm:
                    del L[k]
                for k in to:
                    del A[k]
        for M, key in ((L, "sink"), (A, "rise")):
            while M:
                ek = min(M)
                members = orbit_of(ek, image)
                r = q(M[ek].r)
                for k in members:
                    del M[k]
                out.append({"r": r, "key": ek, "sym": sym, key: members})
        out.sort(key=lambda g: (g["r"], g["key"]))
        return out

    def check(tag, ray, s):
        missing = sum(1 for e in edges.values() if stands(e, ray, s) and e.ek not in laid)
        extra = sum(1 for e in edges.values() if e.ek in laid and not stands(e, ray, s))
        checks.append((tag, len(laid), missing, extra))

    # ── Growth: each heart lays its own places, nearest first ──
    born = {}
    for e in edges.values():
        if stands(e, 0, S0):
            born[e.ek] = round((heart_born[e.h] + e.hd / B["wave_speed"]) * 1e3) / 1e3
    home = set(born)
    waves = {}
    for ek in sorted(home):
        if lead(ek, 0) != ek:
            continue
        members = orbit_of(ek, SYMS[0]["image"])
        waves.setdefault(min(born[k] for k in members), []).append(members)
    # A wave is hundreds of struts due at one instant. Like the loop's bursts it is dealt out as a steady
    # stream of single symmetric sets, innermost first, so no moment of the timeline is larger than a set.
    wave_times = sorted(waves)
    stream, last = 0.0, 0.0
    for wave in wave_times:
        for members in sorted(waves[wave], key=lambda m: (min(q(edges[k].r) for k in m), m[0])):
            last = round(max(wave, stream) * 1e4) / 1e4
            group(last, 0, [], [members], [], B["born"], APPEAR)
            stream = last + len(members) / B["grow_flux"]
    growth = [e for e in events if not e.get("dead")]
    growth.sort(key=lambda e: e["t"])
    grown_at = last + B["born"] + 1
    growth_cages = cages[0]
    del events[:]
    check("grown", 0, S0)
    busy.clear()
    # The loop runs on a clock of its own from zero: nothing from growth is still to come.
    for rec in laid.values():
        rec.worn, rec.due = rec.shown, []

    # ── The loop: out and back on each axis, a turn at the centre between them ──
    # The lattice wants to jump in a few large bursts: on a centred window whole planes of points
    # cross together. Each burst is dealt out instead as a steady stream of single sets, innermost
    # first, so the change ripples outward from the founder.
    stats, segments = [], []
    clock = [0.0, 0.0]   # the stream's clock, and when the last set went

    def run(g, tag):
        going = [m[0] for m in g["moves"]] if "moves" in g else g.get("sink", [])
        size = len(g.get("moves") or g.get("rise") or g.get("sink"))
        t = max(clock[0], clock[1])
        for ek in going:
            t = max(t, busy.get(ek, 0.0))
        clock[1] = t
        group(t, g["sym"], [g["moves"]] if "moves" in g else [], [g["rise"]] if "rise" in g else [],
              [g["sink"]] if "sink" in g else [], B["move_time"], RISE)
        stats.append(dict(tag=tag, t=t, size=size, moves=len(g.get("moves", ())), rise=len(g.get("rise", ())),
                          sink=len(g.get("sink", ()))))
        clock[0] = t + size / B["flux"]

    def undo(g):
        """The same set going the other way."""
        if "moves" in g:
            return dict(sym=g["sym"], moves=[(to, frm) for frm, to in g["moves"]])
        if "sink" in g:
            return dict(sym=g["sym"], rise=g["sink"])
        return dict(sym=g["sym"], sink=g["rise"])

    def settle():
        clock[0] = clock[1] + B["move_time"] + B["blend_time"] + 0.05

    for i, ray in enumerate(RAYS):
        A, changes = amps[i], []
        for e in edges.values():
            lo, hi = e.spans[i]
            if lo >= hi:
                continue
            if S0 < lo < A:
                changes.append((lo, e.ek, 1))
            if S0 < hi < A:
                changes.append((hi, e.ek, -1))
        changes.sort()
        segment = dict(ray=i, start=clock[0], amp=A)
        out, a = [], 0
        while a < len(changes):
            b, leaving, arriving = a, [], []
            while b < len(changes) and changes[b][0] - changes[a][0] < 1e-7:
                (leaving if changes[b][2] < 0 else arriving).append(edges[changes[b][1]])
                b += 1
            for g in sets(leaving, arriving, i):
                out.append(g)
                run(g, ray["name"])
            a = b
        check(ray["name"] + " far end", i, A - 1e-7)
        clock[0] = clock[1] + B["move_time"] + B["rest"]
        segment["turn"] = clock[0]
        # Coming back, every set runs the other way, last out first.
        for g in reversed(out):
            run(undo(g), ray["name"])
        check(ray["name"] + " home", i, S0)
        settle()
        segment["end"] = clock[0]
        # At the centre the next axis takes over: struts sitting exactly on the window's skin change
        # sides. No rotation survives a change of axis, but the mirror all three axes share does.
        nxt = (i + 1) % 3
        leaving = [e for e in edges.values() if e.ek in laid and not stands(e, nxt, S0)]
        arriving = [e for e in edges.values() if e.ek not in laid and stands(e, nxt, S0)]
        for g in sets(leaving, arriving, MIRROR):
            run(g, "turn")
        settle()
        segment["next"] = clock[0]
        segments.append(segment)
    check("loop closed", 0, S0)
    closed = set(laid) == home
    loop = [e for e in events if not e.get("dead")]
    loop.sort(key=lambda e: e["t"])

    # ── Places: only those a strut ever stands on, numbered innermost first ──
    used = set(home)
    for e in loop:
        used.add(e["a"])
        if e["kind"] == MOVE:
            used.add(e["b"])
    order = sorted(used, key=lambda ek: (q(edges[ek].r), ek))
    index = {ek: n for n, ek in enumerate(order)}

    def flat(ev):
        b = index[ev["b"]] if ev["kind"] == MOVE else ev["b"]
        return (ev["t"], ev["kind"], index[ev["a"]], b)

    return dict(
        params=B,
        places=[dict(mid=edges[ek].mid, axis=edges[ek].axis, heart=edges[ek].h) for ek in order],
        hearts=[h.par for h in hearts],
        growth=[flat(e) for e in growth],
        loop=[flat(e) for e in loop],
        grown_at=grown_at, period=clock[0], struts=len(home), home=sorted(index[ek] for ek in home),
        closed=closed, checks=checks, stats=stats, segments=segments, amps=amps,
        growth_cages=growth_cages, cage_log=cage_log,
        rays=[tuple(ray["par"]) for ray in RAYS], axes=[tuple(a) for a in PAR],
        reach=max(edges[ek].r for ek in order) + 0.5,
    )


# ── The table the game reads (BreathingCrystalTable.cs is its other half) ──
#
# Little-endian, every block padded to four bytes:
#   "BRXL", u16 version, u16 family (FAMILY_CODE: the kind of cage this table was baked for)
#   u32 places, hearts, home, growth events, loop events
#   f32 period, grown_at, move_time, born, blend_time, reach
#   3 x f32[3]   the five-, three- and two-fold axes the window slides along (unit, physical space)
#   6 x f32[3]   the lattice's six strut directions (unit)
#   hearts x f32[3]
#   places x f32[3] midpoint, then places x u8 axis, then places x u16 heart
#   home x u16   the places that hold a strut at rest
#   growth: f32[] time, u16[] a, u16[] b, u8[] kind      loop: the same
#   u32 sum of every byte before it
# Lengths are in lattice edges, the founder at the origin. A STATE event's b says whether the
# strut is now an edge of a complete cage of the table's family (1) or of none (0): which state
# a caged strut wears is the game's choice, per element (BreathingCrystalConfigSO).

TABLE_MAGIC = b"BRXL"
TABLE_VERSION = 2


def pack(data):
    P = data["params"]
    places, hearts, home, growth, loop = data["places"], data["hearts"], data["home"], data["growth"], data["loop"]
    if len(places) > 65535 or len(hearts) > 65535:
        raise ValueError("the table indexes places and hearts with sixteen bits")
    out = bytearray()

    def block(fmt, values):
        out.extend(struct.pack("<%d%s" % (len(values), fmt), *values))
        while len(out) % 4:
            out.append(0)

    out.extend(TABLE_MAGIC)
    out.extend(struct.pack("<HH", TABLE_VERSION, FAMILY_CODE[P["family"]]))
    out.extend(struct.pack("<5I", len(places), len(hearts), len(home), len(growth), len(loop)))
    out.extend(struct.pack("<6f", data["period"], data["grown_at"], P["move_time"], P["born"], P["blend_time"], data["reach"]))
    block("f", [c for ray in data["rays"] for c in ray])
    block("f", [c for axis in data["axes"] for c in axis])
    block("f", [c for h in hearts for c in h])
    block("f", [c for p in places for c in p["mid"]])
    block("B", [p["axis"] for p in places])
    block("H", [p["heart"] for p in places])
    block("H", home)
    for events in (growth, loop):
        block("f", [e[0] for e in events])
        block("H", [e[2] for e in events])
        block("H", [e[3] for e in events])
        block("B", [e[1] for e in events])
    out.extend(struct.pack("<I", sum(out) & 0xFFFFFFFF))
    return bytes(out)


def snapshot_lines(data, laps=2):
    """What a faithful player holds after growth and after each lap: one line each, for the C# player to match."""
    n = len(data["places"])
    occupied, cls = [False] * n, [0] * n

    def apply(ev):
        _, kind, a, b = ev
        if kind in (APPEAR, RISE):
            occupied[a], cls[a] = True, 0
        elif kind == SINK:
            occupied[a] = False
        elif kind == MOVE:
            occupied[a], occupied[b], cls[b] = False, True, cls[a]
        else:
            cls[a] = b

    def line(tag):
        h = 2166136261
        for i in range(n):
            h = ((h ^ ((cls[i] + 1) if occupied[i] else 0)) * 16777619) & 0xFFFFFFFF
        counts = [sum(1 for i in range(n) if occupied[i] and cls[i] == c) for c in range(2)]
        return f"{tag} struts {sum(counts)} bare {counts[0]} caged {counts[1]} hash {h:08x}"

    lines = []
    for ev in data["growth"]:
        apply(ev)
    lines.append(line("grown"))
    for lap in range(laps):
        for ev in data["loop"]:
            apply(ev)
        lines.append(line(f"lap {lap + 1}"))
    return lines


# ── Verification: replay the events as the game will, and hold them to the lattice ──

def replay(data, laps=2):
    """Plays growth and then the loop `laps` times, per strut, exactly as the game's player does.
    Returns the problems found (an empty list is a pass) and the numbers a reader wants."""
    problems = []
    n = len(data["places"])
    occupied = [False] * n
    state = [NORMAL] * n
    arrive_at = [-1.0] * n   # when the strut on a place finishes arriving
    transitions = {}

    def apply(ev, where):
        t, kind, a, b = ev
        if kind in (APPEAR, RISE):
            if occupied[a]:
                problems.append(f"{where}: a strut appears on an occupied place {a} at {t:.3f}")
            occupied[a], state[a], arrive_at[a] = True, NORMAL, t
        elif kind == SINK:
            if not occupied[a]:
                problems.append(f"{where}: an empty place {a} sinks at {t:.3f}")
            if arrive_at[a] > t + 1e-9:
                problems.append(f"{where}: place {a} sinks at {t:.3f} before its strut arrived")
            occupied[a] = False
        elif kind == MOVE:
            if not occupied[a]:
                problems.append(f"{where}: an empty place {a} moves at {t:.3f}")
            if occupied[b]:
                problems.append(f"{where}: a strut moves onto an occupied place {b} at {t:.3f}")
            if arrive_at[a] > t + 1e-9:
                problems.append(f"{where}: place {a} moves at {t:.3f} before its strut arrived")
            occupied[a], occupied[b] = False, True
            state[b] = state[a]
            arrive_at[b] = t + data["params"]["move_time"]
        elif kind == STATE:
            if not occupied[a]:
                problems.append(f"{where}: an empty place {a} changes state at {t:.3f}")
            elif state[a] != b:
                transitions[(state[a], b)] = transitions.get((state[a], b), 0) + (1 if where != "growth" else 0)
                state[a] = b
            else:
                problems.append(f"{where}: place {a} is told a state it already wears at {t:.3f}")

    last = -1.0
    for ev in data["growth"]:
        if ev[0] < last - 1e-9:
            problems.append("growth events are out of order")
        last = ev[0]
        apply(ev, "growth")
    home = set(data["home"])
    if {i for i in range(n) if occupied[i]} != home:
        problems.append("growth does not end on the resting crystal")
    snapshots = []
    for lap in range(laps):
        for i in range(n):
            arrive_at[i] = -1.0
        last = -1.0
        for ev in data["loop"]:
            if ev[0] < last - 1e-9:
                problems.append("loop events are out of order")
            last = ev[0]
            apply(ev, f"lap {lap + 1}")
        snapshots.append((tuple(occupied), tuple(state)))
        if {i for i in range(n) if occupied[i]} != home:
            problems.append(f"lap {lap + 1} does not end on the resting crystal")
    for lap in range(1, laps):
        if snapshots[lap] != snapshots[0]:
            problems.append(f"lap {lap + 1} ends in a different crystal than lap 1")
    for tag, _, missing, extra in data["checks"]:
        if missing or extra:
            problems.append(f"lattice check '{tag}': {missing} missing, {extra} extra")
    if not data["closed"]:
        problems.append("the loop does not close")
    for a, b in ((NORMAL, CAGED), (CAGED, NORMAL)):
        if not transitions.get((a, b)):
            problems.append(f"the loop never changes a strut from state {a} to state {b}")
    return problems, transitions


def summary(data):
    loop = data["loop"]
    kinds = [sum(1 for e in loop if e[1] == k) for k in range(5)]
    rest_states = [0, 0]
    n = len(data["places"])
    state = [None] * n
    for t, kind, a, b in data["growth"]:
        if kind in (APPEAR, RISE):
            state[a] = NORMAL
        elif kind == STATE:
            state[a] = b
    for s in state:
        if s is not None:
            rest_states[s] += 1
    busiest, window, j = 0, 1.0, 0
    for i, ev in enumerate(loop):
        while loop[j][0] < ev[0] - window:
            j += 1
        busiest = max(busiest, i - j + 1)
    return dict(struts=data["struts"], places=n, hearts=len(data["hearts"]), period=data["period"],
                grown_at=data["grown_at"], loop_events=len(loop), growth_events=len(data["growth"]),
                glides=kinds[MOVE], rises=kinds[RISE], sinks=kinds[SINK], state_changes=kinds[STATE],
                per_second=len(loop) / data["period"], busiest_second=busiest, rest_states=rest_states,
                cages_at_rest=data["growth_cages"])


def main():
    failed = 0
    for element, family in ELEMENT_FAMILY.items():
        data = bake(dict(family=family))
        s = summary(data)
        problems, transitions = replay(data)
        print(f"{element}: {FAMILY_NAMES[family]}")
        print(f"  struts at rest {s['struts']} on {s['places']} places, {s['hearts']} hearts; "
              f"{s['cages_at_rest']} complete {FAMILY_NAMES[family]} at rest, {s['rest_states'][1]} struts caged")
        print(f"  growth: {s['growth_events']} events over {s['grown_at']:.1f} s")
        print(f"  loop: {s['period']:.1f} s, {s['loop_events']} events ({s['per_second']:.0f} a second, busiest second "
              f"{s['busiest_second']}): {s['glides']} glides, {s['rises']} out of a heart, {s['sinks']} into a heart, "
              f"{s['state_changes']} state changes")
        print("  state changes over two laps: " + ", ".join(
            f"{('bare', 'caged')[a]}->{('bare', 'caged')[b]} {c}" for (a, b), c in sorted(transitions.items())))
        for tag, struts, missing, extra in data["checks"]:
            if missing or extra:
                print(f"  lattice check {tag}: {struts} struts, {missing} missing, {extra} extra")
        for p in problems[:20]:
            print("  FAIL:", p)
        failed += len(problems)
    print("breathing crystal bake:", "OK" if not failed else f"{failed} problem(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
