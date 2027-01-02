"""Eyes that show: a round hole through the head wherever an eye is drawn on it.

In the game a web glows, and a bright eye on a bright head is not there at all (seen in the engine 2026-12-27: stoats,
pheasants and polar bears had no eyes, while a quokka whose eyes sit in open holes looks straight at you). So
body.from_spec cuts a socket through every web that an eye lies on. An eye that is solid stays where it is, a small light
in the dark; one that is only an outline (a hairline in the game) gets its light from the web, which keeps a small island
of itself in the middle of the hole. No limb and no prism moves, and no mesh is added.

An eye is a round closed outline named `Lamp...` (with its `In` half when K.fill has made it solid). A spec that wants an
eye left on the skin says "sockets": False.
"""
import math
import re

EYE = re.compile(r"Lamp(?!.*In$)")
OF_THE_EYE = re.compile(r"(Lamp|Iris)")      # an eye never cuts its own web, nor its pupil's
WIDER, LEAST, MOST = 1.9, 1.1, 2.2           # the hole's radius over the eye's: this many times, and at least / at most this many units more
BIGGEST = 5.5                                # an outline wider than this is a marking or a whole face, not an eye
INSIDE = 0.9                                 # of the way to the web's rim at most: the head keeps an edge round the hole
CORNERS, PLAIN = 12, 8                      # a form already thinned hard to fit the bar gets a plainer hole, and no light
LIGHT = 0.4                                  # the island's radius over the hole's
THIN = 0.012                                  # an outline with less area than this much of its length squared is no eye
DEEP = 4.0                                   # a web this far in front of or behind the eye is another part of the body


def _sub(a, b): return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def eyes(spindles, membranes=()):
    """[(middle, radius, across, up, square, solid)] of every eye: a round closed outline, in its own plane."""
    solid = {m[end] for m in membranes for end in ("a", "b")}
    by_name = {s["name"]: s for s in spindles}
    out = []
    for name, s in by_name.items():
        if not EYE.match(name) or len(s.get("path") or ()) < 5:
            continue
        back = (by_name.get(name + "In") or {}).get("path", [])          # K.fill's other half runs from the root to the far end too
        found = _ring([list(p) for p in s["path"]] + [list(p) for p in back[::-1]])
        if not found:
            continue                 # a line, not a ring
        mid, radius, square = found
        if not 0.3 < radius < BIGGEST:
            continue
        ref = [0.0, 0.0, 1.0] if abs(square[2]) < 0.9 else [1.0, 0.0, 0.0]
        across = _cross(ref, square)
        size = math.sqrt(_dot(across, across))
        across = [v / size for v in across]
        out.append((mid, radius, across, _cross(square, across), square, name in solid))
    return out


def _ring(loop):
    """(middle, radius, square) of a closed outline, by its AREA: the stem an eye hangs by has none, so it moves nothing."""
    o = loop[0]
    fan = [_cross(_sub(p, o), _sub(q, o)) for p, q in zip(loop, loop[1:])]
    whole = [sum(f[c] for f in fan) for c in range(3)]
    size = math.sqrt(_dot(whole, whole))
    extent = max(math.dist(p, q) for p in loop for q in loop)
    if size / 2 < THIN * extent * extent:
        return None                  # a line, or an outline drawn there and back
    square = [c / size for c in whole]
    share = [_dot(f, square) / size for f in fan]
    mid = [o[c] + sum(s * (p[c] - o[c] + q[c] - o[c]) / 3 for s, p, q in zip(share, loop, loop[1:])) for c in range(3)]
    return mid, math.sqrt(size / 2 / math.pi), square


def _seen(eye, p):
    d = _sub(p, eye[0])
    return _dot(d, eye[2]), _dot(d, eye[3]), _dot(d, eye[4])


def _to_line(a, b):
    """How far the eye's middle (the origin) is from the segment a-b."""
    u, v = b[0] - a[0], b[1] - a[1]
    n = u * u + v * v
    t = 0.0 if n < 1e-12 else max(0.0, min(1.0, -(a[0] * u + a[1] * v) / n))
    return math.hypot(a[0] + u * t, a[1] + v * t)


def hole(eye, flat):
    """The socket's radius in one flat web (verts, edges, sway, glow, tris), or None where the eye is not on it."""
    seen = [_seen(eye, p) for p in flat[0]]
    on, rim = False, {}
    for tri in flat[4]:
        a, b, c = (seen[i] for i in tri)
        turns = [p[0] * q[1] - p[1] * q[0] for p, q in ((a, b), (b, c), (c, a))]
        if (min(turns) >= 0 or max(turns) <= 0) and max(map(abs, turns)) > 1e-9 and min(abs(p[2]) for p in (a, b, c)) < DEEP:
            on = True
        for i, j in ((0, 1), (1, 2), (2, 0)):
            e = (min(tri[i], tri[j]), max(tri[i], tri[j]))
            rim[e] = rim.get(e, 0) + 1
    if not on:
        return None
    room = min((_to_line(seen[i], seen[j]) for (i, j), n in rim.items() if n == 1), default=0.0) * INSIDE
    size = min(room, max(eye[1] + LEAST, min(eye[1] + MOST, eye[1] * WIDER)))
    return size if size > eye[1] * 0.8 and size > 0.8 else None


def cut(sheet, holes, plain=False):
    """The web without its faces inside each hole: (sheet, mixes). New points lie on the old faces, so `mixes[n]` says of
    which three old points, and how much of each, new point n is made: whatever a point carries is mixed the same way."""
    verts, edges, sway, glow, tris = sheet
    base, made, mixes, corners = len(verts), {}, [], PLAIN if plain else CORNERS
    for eye, size in holes:
        # no corner of the polygon falls inside the eye's own circle, and its flats touch the socket's
        ring = [(size * math.cos(2 * math.pi * k / corners), size * math.sin(2 * math.pi * k / corners)) for k in range(corners)]
        light = [] if eye[5] or plain or size < 1.7 else [(x * LIGHT, y * LIGHT) for x, y in ring[::2]]
        kept = []
        for tri in tris:
            w = [_seen(eye, _at(verts, mixes, base, i)) for i in tri]
            if min(abs(p[2]) for p in w) > 4 * DEEP or min(_to_line(w[0], w[1]), _to_line(w[1], w[2]), _to_line(w[2], w[0])) >= size and not _covers(w):
                kept.append(tri)
                continue
            left = [[(1.0, 0.0, 0.0), w[0]], [(0.0, 1.0, 0.0), w[1]], [(0.0, 0.0, 1.0), w[2]]]
            pieces = []
            for k in range(corners):
                (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % corners]
                side = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)      # over 0: on the hole's side of this edge
                pieces.append(_clip(left, lambda p: -side(p)))
                left = _clip(left, side)
                if len(left) < 3:
                    break
            if len(left) < 3:         # it only passes near the hole
                kept.append(tri)
                continue
            if light:
                pieces.append(left)
                for n, (x0, y0) in enumerate(light):
                    x1, y1 = light[(n + 1) % len(light)]
                    pieces[-1] = _clip(pieces[-1], lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0))
            for piece in pieces:
                ids = []
                for share, _p in piece:
                    if max(share) > 1 - 1e-7:
                        i = tri[share.index(max(share))]
                    else:
                        mix = _blend([(_mix_of(mixes, base, tri[c]), share[c]) for c in range(3) if share[c] > 1e-9])
                        at = tuple(round(v, 3) for v in _spot(verts, mix))
                        if at not in made:
                            made[at] = base + len(mixes)
                            mixes.append(mix)
                        i = made[at]
                    if not ids or ids[-1] != i:
                        ids.append(i)
                if len(ids) > 2 and ids[0] == ids[-1]:
                    ids.pop()
                kept += [(ids[0], ids[n], ids[n + 1]) for n in range(1, len(ids) - 1) if len({ids[0], ids[n], ids[n + 1]}) == 3]
        tris = kept
    mix = lambda rows: rows + [[sum(rows[i][c] * s for i, s in m) for c in range(len(rows[0]))] for m in mixes]
    return (mix([list(v) for v in verts]), edges, mix([list(v) for v in sway]), mix([list(v) for v in glow]), tris), mixes


def _covers(w):
    turns = [p[0] * q[1] - p[1] * q[0] for p, q in ((w[0], w[1]), (w[1], w[2]), (w[2], w[0]))]
    return min(turns) >= 0 or max(turns) <= 0


def _clip(poly, side):
    out = []
    for n, (share, p) in enumerate(poly):
        share2, q = poly[(n + 1) % len(poly)]
        a, b = side(p), side(q)
        if a >= 0:
            out.append([share, p])
        if (a > 0 > b) or (a < 0 < b):
            t = a / (a - b)
            out.append([tuple(x + (y - x) * t for x, y in zip(share, share2)), tuple(x + (y - x) * t for x, y in zip(p, q))])
    return out


def _mix_of(mixes, base, i):
    return [(i, 1.0)] if i < base else mixes[i - base]


def _blend(parts):
    out = {}
    for mix, share in parts:
        for i, s in mix:
            out[i] = out.get(i, 0.0) + s * share
    return sorted(out.items())


def _spot(verts, mix):
    return [sum(verts[i][c] * s for i, s in mix) for c in range(3)]


def _at(verts, mixes, base, i):
    return verts[i] if i < base else _spot(verts, mixes[i - base])


def self_test():
    """A hole is cut, the right size, through both sides; an eye off the web or in an open face cuts nothing."""
    import organic
    a = {"path": [[1, 0, 0], [20, 0, -20], [1, 0, -40]], "sway": None, "glow": None}
    b = {"path": [[-1, 0, 0], [-20, 0, -20], [-1, 0, -40]], "sway": None, "glow": None}
    flat = organic.sheet(a, b, 5, every=2.6)
    round_ = organic.sheet(a, b, 5, every=2.6, puff=0.6, most=8.0)
    ring = lambda x, z, r, name="Lamp0": {"name": name, "path": [[x + r * math.cos(t * math.pi / 4), 0, z + r * math.sin(t * math.pi / 4)] for t in range(9)]}
    eye = eyes([ring(4, -20, 1.4)], [{"a": "Lamp0", "b": "Lamp0In"}])[0]
    size = hole(eye, flat)
    (verts, _e, sway, glow, tris), mixes = cut(round_, [(eye, size)])
    area = lambda V, T: sum(abs((V[j][0] - V[i][0]) * (V[k][2] - V[i][2]) - (V[k][0] - V[i][0]) * (V[j][2] - V[i][2])) / 2 for i, j, k in T)
    polygon = CORNERS / 2 * size * size * math.sin(2 * math.pi / CORNERS)
    lost = area(round_[0], round_[4]) - area(verts, tris)
    (lit, _e, _s, _g, faces), _m = cut(round_, [(eyes([ring(4, -20, 1.4)])[0], size)])
    near = min(min(math.hypot(verts[i][0] - 4, verts[i][2] + 20) for i in t) for t in tris)
    checks = [
        ("the eye is found", math.dist(eye[0], [4, 0, -20]) < 0.05 and abs(eye[1] - 1.4) < 0.1),
        ("the hole is wider than the eye", eye[1] + LEAST <= size + 1e-6 <= eye[1] + MOST + 1e-5),
        ("exactly the hole is lost", abs(lost - polygon) < 0.02 * polygon),
        ("an outline gets a light in it", abs(area(lit, faces) - area(verts, tris) - 3 * (LIGHT * size) ** 2 * math.sin(math.pi / 3)) < 0.02 * polygon),
        ("no face is left inside it", near > size * math.cos(math.pi / CORNERS) - 0.02),
        ("every point carries sway and glow", len(verts) == len(sway) == len(glow) == len(round_[0]) + len(mixes)),
        ("a mix is a whole", all(abs(sum(s for _i, s in m) - 1) < 1e-6 for m in mixes)),
        ("an eye beside the web cuts nothing", hole(eyes([ring(40, -20, 1.4)])[0], flat) is None),
        ("an eye at the rim keeps the rim", (hole(eyes([ring(17.6, -20, 1.0)])[0], flat) or 0) < 2.4),
        ("a stem does not move the eye", math.dist(eyes([dict(ring(4, -20, 1.4), path=[[9, 0, -14], [7, 0, -17]] + ring(4, -20, 1.4)["path"] + [[7, 0, -17], [9, 0, -14]])])[0][0], [4, 0, -20]) < 0.1),
        ("a line is not an eye", eyes([{"name": "Lamp0", "path": [[n, 0, -n * n / 160] for n in range(8)]}]) == []),
        ("a marking is not an eye", eyes([ring(4, -20, 1.4, "Spot0")]) == []),
    ]
    return [name for name, ok in checks if not ok]


if __name__ == "__main__":
    failed = self_test()
    print("sockets self-test:", "ok" if not failed else "FAIL " + "; ".join(failed))
    raise SystemExit(1 if failed else 0)
