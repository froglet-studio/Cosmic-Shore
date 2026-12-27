"""Helpers a celestial spec is written with (not a spec: the leading underscore keeps it out of `celestial.py --all`).

A body repeats round its travel axis (law L6), so a spec states ONE limb and `ring` turns it into n. `elements` writes
the four element forms from the body itself: Mass's scale is solved from the shield clearance the checker measures
(celestial.shield_dist), never typed in, and Space follows it by the fixed ratio.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import celestial as C  # noqa: E402


def angles(n, phase=90.0):
    """n angles evenly round the travel axis, in RADIANS (ready for polar); `phase` is where the first one is, in DEGREES."""
    return [math.radians(phase + 360.0 * k / n) for k in range(n)]


def find(limbs, name):
    """The limb called `name` in a list of limbs (never pick a limb by its place in the list)."""
    for s in limbs:
        if s["name"] == name:
            return s
    raise SystemExit(f"no limb called {name}: " + ", ".join(s["name"] for s in limbs))


def rz(point):
    """(radius, z) of a point: what to hand P(radius, z) to make the same point on every copy round the axis."""
    return (point[0] ** 2 + point[1] ** 2) ** 0.5, point[2]


def polar(r, a, z):
    """A point r out from the travel axis at angle a (RADIANS, as angles() returns them), z along it."""
    return [round(r * math.cos(a), 6), round(r * math.sin(a), 6), round(z, 6)]


def domed(a, c, wide, high, droop=0.9, vane=0.0, reach=1e9):
    """P(r, z) for an animal drawn from above, with depth put into the drawing: a point keeps its r and z and is lifted
    square to the plane. Between c - wide and c + wide the back is a dome `high` tall, highest on the line z = c; past
    that edge what sticks out bends down by `droop` (legs), or up by `vane` (wings held in a V). Nothing past `reach`
    is lifted, and the lift grows from nothing at the axis, so the body still starts on the heart."""
    def P(r, z):
        d = abs(z - c)
        up = high * (1.0 - (d / wide) ** 2) if d < wide else -(d - wide) * droop
        up = (up + vane * d) * min(1.0, max(0.0, r) / 16.0) * min(1.0, max(0.0, 1.0 - (r - reach) / 24.0))
        return [round(r * math.cos(a) - up * math.sin(a), 6), round(r * math.sin(a) + up * math.cos(a), 6), round(z, 6)]
    return P


def aloft(a, body=9.0, bank=0.45, ease=0.35):
    """P(r, z) for a flyer of N = 2 drawn from above, wings to left and right, that BANKS: past `body` a point is lifted
    square to the plane by a slope `bank` that eases off towards the tips, one wing up and the other down. Both wings up
    in a V would give the body an up (law L6). Without a bank the bird is a sheet of paper from the side and from ahead."""
    def P(r, z):
        d = max(0.0, r - body)
        up = bank * d * (1.0 - ease * min(1.0, d / 60.0))
        return [round(r * math.cos(a) - up * math.sin(a), 6), round(r * math.sin(a) + up * math.cos(a), 6), round(z, 6)]
    return P


def across(P, a, c, p, q):
    """A band over a domed back: from point p on one edge to q on the other, over the middle line z = c on the way. Drawn
    straight from edge to edge it would cut through the body and look flat from the side."""
    r = 0.5 * sum((x[0] * math.cos(a) + x[1] * math.sin(a)) for x in (p, q))
    return [p, P(r, c), q]


def lerp(a, b, t):
    return [round(a[i] + (b[i] - a[i]) * t, 6) for i in range(3)]


def spindle(name, parent, a, b, girth=1.0):
    return {"name": name, "parent": parent, "mesh": "braid", "from": list(a), "to": list(b), "girth": girth}


def on(s, name, kind, t, size, role=None, out=0.0):
    """A prism riding spindle s at share t of its length, its long axis along the limb, pushed `out` from the axis."""
    at = lerp(s["from"], s["to"], t)
    if out:
        r = math.hypot(at[0], at[1])
        if r > 1e-6:
            at = [round(at[0] * (r + out) / r, 6), round(at[1] * (r + out) / r, 6), at[2]]
    axis = [round(s["to"][i] - s["from"][i], 6) for i in range(3)]
    p = {"name": name, "spindle": s["name"], "kind": kind, "at": at, "size": list(size), "axis": axis}
    if role:
        p["role"] = role
    return p


def chain(prefix, parent, points, girth=1.0):
    """A limb of several spindles end to end (a lash, a flute): each the child of the one before, so the game's
    FaunaAttackDriver finds it as one chain and whips it."""
    out = []
    for i in range(len(points) - 1):
        out.append(spindle(f"{prefix}_{i}", parent if i == 0 else f"{prefix}_{i - 1}", points[i], points[i + 1], girth))
    return out


def elements(prisms, margin=1.01, mass=None):
    """The four element forms (law L8). Mass grows until the heart's swing clears every plain prism's shield, and is
    never SMALLER than the base body ("let mass have size", Docs/ECOSYSTEM.md 64.8: a body is grown to hold the swing,
    never shrunk to it; a body that already clears it keeps its size, and Space still out-spans it 1.6477 x)."""
    plain = [p for p in prisms if p["kind"] == "health"]
    need = max(C.MASS_SWING / max(C.shield_dist(p, [0, 0, 0]), 1e-9) for p in plain)
    floor = max(1.0, math.ceil(need * margin * 100) / 100)
    # `mass` is a species' own Mass size, for one that should be BIGGER than the law's floor (the Ray's leviathan)
    mass = max(floor, float(mass)) if mass else floor
    return {"Mass": {"body_scale": mass, "shield_all": True},
            "Charge": {"body_scale": 1.0, "all_danger": True},
            "Space": {"body_scale": round(mass * C.SPACE_OVER_MASS, 4), "erode_spindle": True,
                      "span_over_mass": C.SPACE_OVER_MASS, "stinger_thins": True},
            "Time": {"body_scale": 1.0, "speed_scale": C.TIME_SPEED}}


# ---- grown limbs (organic.py; the relaxed laws of 2026-11-16) ----

def grown(name, parent, points, girth=(0.5, 0.2), design=None, sway=None, normal=None, **own):
    """A limb grown along a smooth curve through `points`, its girth running from girth[0] to girth[1]. `design` names
    a spindle design (spindle.DESIGNS: how the wire of this limb is made); any other keyword (strands, twist, step,
    barbs, glow, ties ...) is this limb's own and wins over its design."""
    s = {"name": name, "parent": parent, "mesh": "grown", "path": [list(p) for p in points], "from": list(points[0]),
         "to": list(points[-1]), "girth": list(girth)}
    if design:
        s["design"] = design
    if sway:
        s["sway"] = dict(sway)
    if normal:
        s["normal"] = list(normal)
    s.update(own)
    return s


def spiral(a, centre, r0, turns, shrink, start=math.pi, steps=9):
    """Points of a logarithmic spiral lying in the plane through the travel axis at angle a: `centre` is (radius, z),
    the coil starts r0 from it at angle `start` and winds `turns` times, its radius falling by `shrink` a radian."""
    out = []
    n = int(turns * steps) + 1
    for i in range(n):
        th = 2 * math.pi * turns * i / (n - 1)
        rho = r0 * math.exp(-shrink * th)
        out.append(polar(centre[0] + rho * math.cos(start + th), a, centre[1] + rho * math.sin(start + th)))
    return out


def along(s, t):
    """The point a share t of the way down a grown limb, and the direction it runs there."""
    import organic
    pts = organic.curve(tuple(map(tuple, s["path"])), 41)
    i = min(39, max(0, int(round(t * 40))))
    a, b = pts[i], pts[i + 1]
    return [round(v, 6) for v in a], [round(b[c] - a[c], 6) for c in range(3)]


def plates(limb, shares, size=(0.5, 1.5, 3.2), kind="health"):
    """Health prisms seated down a limb, one at each share of its length."""
    out = []
    for t in shares:
        at, axis = along(limb, t)
        out.append({"name": f"{limb['name']}P{int(round(t * 100))}", "spindle": limb["name"], "kind": kind, "at": at, "size": list(size), "axis": axis})
    return out


def web(a, b, across=5, every=None):
    """A membrane between two limbs (the limbs, or their names) that run the same way. `every`: the units from row to row
    (1.3 when left out). A big plain web needs few: 2.6 costs half, and lets a heavy form thin it further."""
    a, b = (x if isinstance(x, str) else x["name"] for x in (a, b))
    return {"name": f"Web{a}{b}", "a": a, "b": b, "across": across, **({"every": every} if every else {})}


def splay(limb, a, out, by=0.3):
    """Lean a limb drawn in the plane of angle `a` out of it by `out` units: a wing or a leg to each side of the body, one
    with +out and one with -out. The lean grows over the first `by` of the way (and falls back over the last, when the
    limb is a closed outline), so the root stays where it was. Call it before anything is seated on the limb."""
    path = limb["path"]
    closed = math.dist(path[0], path[-1]) < 0.5
    side, last = polar(1.0, a + math.pi / 2, 0.0), len(path) - 1
    for i, p in enumerate(path):
        t = i / last
        w = min(1.0, (min(t, 1.0 - t) * 2.0 if closed else t) / by)
        w = w * w * (3.0 - 2.0 * w)
        path[i] = [round(p[c] + out * w * side[c], 6) for c in range(3)]
    limb["to"] = list(path[-1])
    return limb


def round_out(membranes, names, puff=0.6):
    """Say how round these webs are (`Web` + its two limbs): each bulges to both sides by `puff` of its half width. A flat
    body is rounded without being asked (rounding.py); this is for a part that should be rounder or thinner, or 0 for flat."""
    for name in names:
        next(m for m in membranes if m["name"] == name)["puff"] = puff


def fill(name, limbs, membranes, prisms=(), across=3, every=2.6):
    """Make a closed outline (a paw, an ear, a leg drawn all the way round) solid: cut it at the far end into two limbs
    that both leave the root, `name` out and `name`In back, and web them. Nothing moves: what was seated on the outline
    keeps its place and belongs to the half it sits on. Call it last, when the outline's claws and prisms are made.
    An open outline is under a pixel wide in the game from 200 units (view.py --in-game), so a leg left open is not seen."""
    import organic
    whole = find(limbs, name)
    pts = organic.smooth(whole["path"], 41)
    root = [(x + y) / 2 for x, y in zip(pts[0], pts[-1])]
    far = max(range(8, 33), key=lambda i: math.dist(pts[i], root))
    keep = lambda run: [[round(v, 6) for v in run[i]] for i in sorted({round(j * (len(run) - 1) / 8) for j in range(9)})]
    there, back = pts[:far + 1], pts[far:][::-1]
    whole["path"] = keep(there)
    other = dict(whole, name=name + "In", path=keep(back), filled=True)
    limbs.insert(next(i for i, s in enumerate(limbs) if s is whole) + 1, other)
    nearer = lambda q: min(math.dist(q, p) for p in back) < min(math.dist(q, p) for p in there)
    for s in limbs:
        if s.get("parent") == name and nearer(s["path"][0]):
            s["parent"] = other["name"]
    for p in prisms:
        if p["spindle"] == name and nearer(p["at"]):
            p["spindle"] = other["name"]
    membranes.append(web(whole, other, across, every=every))
    return whole, other


def stout(names, limbs, membranes, a, wide=(5.0, 3.2), every=3.4, light=False):
    """Give legs that are drawn as one line some width: each gets a twin beside it, `wide` away at the top and at the foot,
    in the plane the animal is drawn in (`a`: its angle), and a web between. The leg itself does not move, nor what sits on it.
    `light` makes the twin a bare edge, without barbs and with half the points: for a body near the vertex limit."""
    out = polar(1.0, a + math.pi / 2, 0.0)
    for name in names:
        leg = find(limbs, name)
        path, twin = leg["path"], [leg["path"][0]]
        for i in range(1, len(path)):
            t = [path[min(i + 1, len(path) - 1)][c] - path[i - 1][c] for c in range(3)]
            d = [t[1] * out[2] - t[2] * out[1], t[2] * out[0] - t[0] * out[2], t[0] * out[1] - t[1] * out[0]]
            size = math.sqrt(sum(v * v for v in d)) or 1.0
            w = wide[0] + (wide[1] - wide[0]) * i / (len(path) - 1)
            twin.append([round(path[i][c] + d[c] / size * w, 6) for c in range(3)])
        other = dict(leg, name=name + "In", parent=name, path=twin, to=list(twin[-1]), filled=True)
        if light:
            other.update(barbs=False, section=2, step=round((leg.get("step") or 2.4) * 1.8, 3))
        limbs.insert(next(i for i, s in enumerate(limbs) if s is leg) + 1, other)
        membranes.append(web(leg, other, 2, every=every))


def stout_all(families, limbs, membranes, n, wide=(1.4, 1.0), every=5.0, light=False):
    """`stout` for every limb of a family, each in its own half of the body: "Stilt#_#" is all the stilts. A limb that is one
    bare line is under a pixel wide in the game, so a spider was a dot without legs. No limb and no prism moves."""
    for family in families:
        names = [s["name"] for s in limbs if re.fullmatch(family.replace("#", r"\d+"), s["name"])]
        if not names or len(names) % n:
            raise ValueError(f"{family}: {len(names)} limbs do not share out over {n} halves")
        for i, name in enumerate(names):
            stout([name], limbs, membranes, angles(n)[i * n // len(names)], wide, every, light)
            find(limbs, name + "In")["shell"] = True      # the strip is part of its limb: it must not count as a limb the attack whips


def sting(limb, z, long=5.0):
    """The one danger prism, on the axis at the end of `limb`: its front at z."""
    return {"name": "Sting", "spindle": limb["name"], "kind": "danger", "role": "stinger", "at": [0, 0, round(z - long / 2, 6)],
            "size": [0.5, 0.5, long], "axis": [0, 0, 1]}


# ---- what an element form adds, in one table (each spec's "forms"): see `form` ----
GROWTHS = {
    "stream": dict(girth=(0.25, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 1.8, "pow": 1.3, "phase": 1.0}),
    "blade": dict(girth=(1.1, 0.08), design="spar", step=1.8, barbs=False, sway={"dir": "radial", "amp": 0.4, "waves": 0.3}),
    "prop": dict(girth=(1.0, 0.35), design="rib", step=2.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3}),
    "thread": dict(girth=(0.14, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9}),
}


def form(limbs, n, feeling, grow=(), struts=(), thorns=(), bare=(), change=None):
    """One element form, written as what it grows on EVERY copy of the body (names carry `{k}`):

    grow    (kind of GROWTHS, limb, share down it, (out, along, off the plane), length[, bend along the axis])
    struts  (limb, share, limb, share): a brace from one to the other
    thorns  limbs that get a row of thorns on their outer side; `bare`: limbs that lose their sparks
    """
    add, changed = [], dict(change or {})
    for k, a in enumerate(angles(n)):
        for i, (kind, limb, share, d, long, *bend) in enumerate(grow):
            host = limb.format(k=k)
            p0 = along(find(limbs, host), share)[0]
            size = math.sqrt(sum(v * v for v in d))
            pts = [p0]
            for f in (0.35, 0.7, 1.0):
                step = [polar(d[0] / size * long * f, a, d[1] / size * long * f + (bend[0] if bend else 0.0) * f * f), polar(d[2] / size * long * f, a + math.pi / 2, 0.0)]
                pts.append([p0[c] + step[0][c] + step[1][c] for c in range(3)])
            add.append(grown(f"{kind.capitalize()}{i}{k}", host, pts, **GROWTHS[kind]))
        for i, (one, s, other, t) in enumerate(struts):
            p, q = along(find(limbs, one.format(k=k)), s)[0], along(find(limbs, other.format(k=k)), t)[0]
            brace = grown(f"Brace{i}{k}", one.format(k=k), [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.45, 0.3), design="rib", step=2.0)
            brace["to_limb"] = other.format(k=k)
            add.append(brace)
        for limb in thorns:
            changed[limb.format(k=k)] = {"barbs": {"count": 6, "length": [2.0, 1.0], "angle": 62.0, "sides": 1, "dir": [round(v, 6) for v in polar(1.0, a, 0.0)], "flutter": 0.1}}
        for limb in bare:
            changed[limb.format(k=k)] = {"barbs": False}
    for s in limbs:
        if s.get("filled") and (thorns or bare):          # the way back of an outline made solid (`fill`): the way out carries the sparks and thorns
            changed.setdefault(s["name"], {"barbs": False})
    out = {"feeling": feeling, "add": add}
    if changed:
        out["change"] = changed
    return out


def keel(k, a, parent, outline, depth, **own):
    """The rib that gives a flat trunk its thickness: the trunk's outline (r, z), turned a quarter and `depth` as deep."""
    return grown(f"Keel{k}", parent, [polar(r * depth if i else r, a + math.pi / 2, z) for i, (r, z) in enumerate(outline)], **{**dict(girth=(0.4, 0.2), design="rib", section=2, step=2.6), **own})


def hoop(name, host, a, z, fat, girth=(1.0, 1.0), step=2.2, **own):
    """Half a ring round the body at height z: from the side limb `host` over the face to the far side, `fat` times as high as
    the body is wide there. With its twin on the other face it gives a body drawn flat a real thickness."""
    p = min((along(host, i / 90)[0] for i in range(91)), key=lambda q: abs(q[2] - z))
    r = math.hypot(p[0], p[1])
    arc = [(r * math.cos(math.pi * j / 8), fat * r * math.sin(math.pi * j / 8)) for j in range(1, 9)]
    return grown(name, host["name"], [p] + [polar(math.hypot(x, y), a + math.atan2(y, x), p[2]) for x, y in arc], girth=girth, design="rib", section=2, step=step, shell=True, **own)


def ridge(name, hoops, z0, z1, girth=(1.1, 0.8), step=2.2, **own):
    """The line of the back: from the middle at z0, over the top of every hoop in turn, to the middle again at z1."""
    return grown(name, "Core", [[0, 0, z0]] + [along(h, 0.5)[0] for h in hoops] + [[0, 0, z1]], girth=girth, design="rib", section=2, step=step, shell=True, **own)


THIN = ("Leaf", "Fluke", "Fan", "Fin", "Sail", "Hem", "Tail", "Scissor", "Vane", "Net", "Quill", "Plume")          # sheets that are meant to be sheets


def solid(spec, hoops=6, lift=0.55, thin=THIN, z0=None, z1=None, line=True):
    """Give a two-sided body that was drawn flat its thickness, in place. Wherever a web joins the two sides of the body (its
    limbs `Name0` and `Name1`), half rings go over it at even steps down the body, `lift` times as high as the body is wide
    there (less for the very wide), and one line runs along their tops. Seen from above the outline does not change. Call it on the finished SPEC; `z0`
    and `z1` limit it to a stretch of the body, and `thin` names the sheets to leave alone."""
    limbs = spec["spindles"]
    by = {s["name"]: s for s in limbs}
    hosts = [by[w["a"]] for w in spec["membranes"] if w["a"].endswith("0") and "_" not in w["a"] and w["b"] == w["a"][:-1] + "1" and not w["a"].startswith(tuple(thin))]
    walk = [(p[2], math.hypot(p[0], p[1]), h) for h in hosts for p in (along(h, i / 60)[0] for i in range(61))]
    top, end = max(p[0] for p in walk) if z0 is None else z0, min(p[0] for p in walk) if z1 is None else z1
    made = []
    for j in range(hoops):
        z = top + (end - top) * (j + 0.6) / (hoops + 0.2)
        if abs(z) < 3.2:          # the heart sits here, and stays clear
            z = -3.4
        near = [p for p in walk if abs(p[0] - z) < 1.6]
        if not near:
            continue
        r, host = max(((p[1], p[2]) for p in near), key=lambda q: q[0])
        if r < 1.6:
            continue
        high = lift * (r if r < 8.0 else 8.0 * (r / 8.0) ** 0.4)
        made.append((z, r, high, host, j))
    if not made:
        raise ValueError(f"{spec['species']}: no web joins its two sides, so there is nothing to put a hoop over")
    new = []
    for k, a in enumerate(angles(2)):
        mine = []
        for z, r, high, host, j in made:
            limb = by[host["name"][:-1] + str(k)]
            own = {"sway": limb["sway"]} if "sway" in limb else {}
            at = min((along(limb, i / 60)[0] for i in range(61) if abs(math.hypot(*along(limb, i / 60)[0][:2]) - r) < 2.5), key=lambda q: abs(q[2] - z))
            arc = [(r * math.cos(math.pi * i / 8), high * math.sin(math.pi * i / 8)) for i in range(1, 9)]
            mine.append(grown(f"Round{k}_{j}", limb["name"], [at] + [polar(math.hypot(x, y), a + math.atan2(y, x), at[2]) for x, y in arc], girth=(1.0, 1.0), design="rib", section=2, step=2.4, shell=True, **own))
        new += mine
        if line and len(mine) > 1 and all("sway" not in h or h["sway"]["amp"] < 1.6 for h in mine):
            tops = [q for q in (along(h, 0.5)[0] for h in mine) if q[2] < -2.0]
            deep = min(s["to"][2] for s in limbs if s["name"] == "Core")
            if len(tops) > 1 and tops[0][2] > deep:
                last = tops[-1]
                close = [0, 0, last[2] - 5.0] if last[2] - 5.0 > deep else [last[0] * 0.5, last[1] * 0.5, last[2] - 3.0]
                new.append(grown(f"Spine{k}", "Core", [[0, 0, min(-1.8, tops[0][2] + 2.5)]] + tops + [close], girth=(1.1, 0.8), design="rib", section=2, step=2.4, shell=True))
    limbs += new
    change = spec["forms"]["Charge"].setdefault("change", {})
    for s in new:
        change[s["name"]] = {"barbs": False}


def lifted(r, a, z, h):
    """`polar`, pushed h off the plane the copy lies in: how a limb arches out of a flat plan. On a two-sided body one
    side then rises as the other falls, so it is never a line seen edge-on."""
    p, q = polar(r, a, z), polar(h, a + math.pi / 2, 0.0)
    return [p[0] + q[0], p[1] + q[1], p[2]]


def arch(r, reach, up, down):
    """How high a jointed limb stands at r of its `reach`: up to a knee about halfway, then down to its foot."""
    return up * math.sin(math.pi * min(1.0, r / reach)) - down * (r / reach) ** 2


def pawed(name, root, shares, joints, a, widths=(1.8, 1.1, 2.4), claws=3, reach=2.6, lift=0.1, girth=(1.1, 0.8), step=2.2, sway=None):
    """A limb of a beast spread flat like a hide: ONE closed outline round a line of `joints` (r, z), broad where it leaves `root`, slim at the wrist and broad
    again at the paw. It leaves `root` at shares[0] and comes back at shares[1]. `widths` are half widths at the root, the wrist and the paw; `claws` run
    `reach` past the paw (0 for a hoof). Returns the outline first, then the claws, each a child of it. Named by both blind readers on the lion and the wolf."""
    start = rz(along(root, shares[0])[0])
    line = [start] + [tuple(j) for j in joints]
    n = len(line) - 1
    left, right = [], []
    for i in range(1, n + 1):
        (r0, z0), (r1, z1) = line[i - 1], line[min(i + 1, n)]
        d = math.hypot(r1 - r0, z1 - z0) or 1.0
        nr, nz = -(z1 - z0) / d, (r1 - r0) / d
        t = i / (n - 1) if n > 1 else 1.0
        w = widths[0] + (widths[1] - widths[0]) * min(1.0, t) if i < n else widths[2]
        left.append((line[i][0] + nr * w, line[i][1] + nz * w))
        right.append((line[i][0] - nr * w, line[i][1] - nz * w))
    d = math.hypot(line[n][0] - line[n - 1][0], line[n][1] - line[n - 1][1]) or 1.0
    ur, uz = (line[n][0] - line[n - 1][0]) / d, (line[n][1] - line[n - 1][1]) / d
    tip = (line[n][0] + ur * widths[2], line[n][1] + uz * widths[2])
    U = lambda q: lifted(q[0], a, q[1], lift * q[0])
    ring = [along(root, shares[0])[0]] + [U(q) for q in left] + [U(tip)] + [U(q) for q in reversed(right)] + [along(root, shares[1])[0]]
    limb = grown(name, root["name"], ring, girth=girth, design="rib", section=2, step=step, sway=sway)
    out = [limb]
    for j in range(claws):
        m = (j - (claws - 1) / 2) / max(1.0, (claws - 1) / 2) if claws > 1 else 0.0
        base = (tip[0] - (0.25 * abs(m)) * ur * widths[2] - m * uz * widths[2] * 0.7, tip[1] - (0.25 * abs(m)) * uz * widths[2] + m * ur * widths[2] * 0.7)
        want = U(base)
        t = min((s / 200 for s in range(201)), key=lambda s: math.dist(along(limb, s)[0], want))
        end = (base[0] + ur * reach - m * uz * 0.8, base[1] + uz * reach + m * ur * 0.8)
        out.append(grown(f"{name}Claw_{j}", name, [along(limb, t)[0], U(end)], girth=(0.6, 0.1), design="spar", section=2, step=1.8, sway=sway))
    return out


def leg(name, parent, share, joints, a, wide=0.8, hook=1.8, lift=0.12, **own):
    """An insect's limb: one closed thin outline out along `joints` (r, z) and back, joined to `parent` at both ends, with one bent wire for its two hooks.
    Returns the outline and the hooks. Every insect drawn with it was named by both blind readers."""
    dress = dict(design="rib", section=2, **own)
    line = [rz(along(parent, share)[0])] + joints
    left, right = [], []
    for i in range(1, len(line)):
        (r0, z0), (r1, z1) = line[i - 1], line[min(i + 1, len(line) - 1)]
        d = math.hypot(r1 - r0, z1 - z0) or 1.0
        w = wide * (1.0 - 0.6 * i / (len(line) - 1))
        left.append((line[i][0] - (z1 - z0) / d * w, line[i][1] + (r1 - r0) / d * w))
        right.append((line[i][0] + (z1 - z0) / d * w, line[i][1] - (r1 - r0) / d * w))
    U = lambda p: lifted(p[0], a, p[1], lift * p[0])
    limb = grown(name, parent["name"], [along(parent, share)[0]] + [U(p) for p in left + right[::-1]] + [along(parent, min(1.0, share + 0.05))[0]], girth=(1.0, 0.8), step=1.9, **dress)
    (r0, z0), (r1, z1) = line[-2], line[-1]
    d = math.hypot(r1 - r0, z1 - z0)
    ur, uz = (r1 - r0) / d, (z1 - z0) / d
    at = min((along(limb, s / 100)[0] for s in range(101)), key=lambda p: math.dist(p, U(line[-1])))
    hooks = grown(name + "Hook", name, [at, U((r1 + ur * hook - uz * 1.1, z1 + uz * hook + ur * 1.1)), U((r1 + ur * 0.4, z1 + uz * 0.4)), U((r1 + ur * hook + uz * 1.1, z1 + uz * hook - ur * 1.1))],
                  girth=(0.6, 0.4), step=1.6, **dress)
    return [limb, hooks]
